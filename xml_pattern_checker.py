#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import sys
from collections import defaultdict
import os

class XMLPatternChecker:
    def __init__(self):
        # Auto-detect all XML files as templates
        self.templates = self.get_xml_templates()
    
    def get_xml_templates(self):
        """Auto-detect all XML files in current directory as templates"""
        templates = {}
        for file in os.listdir('.'):
            if file.endswith('.xml'):
                # Use filename without extension as key
                key = file.replace('.xml', '')
                templates[key] = file
        return templates
    
    def get_element_path(self, element, root):
        """Get XPath-like path for an element"""
        path = []
        current = element
        while current != root:
            parent = root.find(f".//*[{list(root.iter()).index(current)}]/..")
            if parent is None:
                break
            siblings = [e for e in parent if e.tag == current.tag]
            if len(siblings) > 1:
                idx = siblings.index(current)
                path.append(f"{current.tag}[{idx}]")
            else:
                path.append(current.tag)
            current = parent
        return "/".join(reversed(path))
    
    def extract_patterns(self, xml_file):
        """Extract value patterns from XML file"""
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        patterns = {}
        value_groups = defaultdict(list)
        
        # Get all elements with text content
        for elem in root.iter():
            if elem.text and elem.text.strip():
                path = self.get_xpath(elem, root)
                value = elem.text.strip()
                patterns[path] = value
                value_groups[value].append(path)
        
        return patterns, value_groups
    
    def get_xpath(self, element, root):
        """Generate XPath for element"""
        path_parts = []
        current = element
        
        while current is not None and current != root:
            tag = current.tag.split('}')[-1] if '}' in current.tag else current.tag
            
            # Find parent
            parent = None
            for p in root.iter():
                if current in list(p):
                    parent = p
                    break
            
            if parent is not None:
                siblings = [child for child in parent if child.tag == current.tag]
                if len(siblings) > 1:
                    index = siblings.index(current) + 1
                    path_parts.append(f"{tag}[{index}]")
                else:
                    path_parts.append(tag)
            else:
                path_parts.append(tag)
            
            current = parent
        
        return "/" + "/".join(reversed(path_parts))
    
    def compare_files(self, template_type, uploaded_file):
        """Compare uploaded file with template"""
        if template_type not in self.templates:
            return f"Invalid template. Choose from: {list(self.templates.keys())}"
        
        template_file = self.templates[template_type]
        if not os.path.exists(template_file):
            return f"Template file {template_file} not found"
        
        if not os.path.exists(uploaded_file):
            return f"Uploaded file {uploaded_file} not found"
        
        try:
            # Extract patterns from both files
            template_patterns, template_groups = self.extract_patterns(template_file)
            uploaded_patterns, uploaded_groups = self.extract_patterns(uploaded_file)
            
            results = []
            results.append(f"=== PATTERN ANALYSIS ===\n")
            results.append(f"Template: {template_file}")
            results.append(f"Comparing: {uploaded_file}\n")
            
            # Find value groups that were consistent in template but changed in uploaded
            inconsistencies = []
            
            for value, paths in template_groups.items():
                if len(paths) > 1:  # Value appears multiple times in template
                    uploaded_values = []
                    for path in paths:
                        if path in uploaded_patterns:
                            uploaded_values.append(uploaded_patterns[path])
                        else:
                            uploaded_values.append("MISSING")
                    
                    # Check if all uploaded values are the same
                    unique_uploaded = set(uploaded_values)
                    if len(unique_uploaded) > 1:
                        inconsistencies.append({
                            'template_value': value,
                            'paths': paths,
                            'uploaded_values': uploaded_values
                        })
            
            if inconsistencies:
                results.append("🔍 PATTERN INCONSISTENCIES FOUND:")
                results.append("=" * 50)
                
                for inc in inconsistencies:
                    results.append(f"\n📍 Template had consistent value: '{inc['template_value']}'")
                    results.append("   But uploaded file has different values at these locations:")
                    
                    for i, (path, uploaded_val) in enumerate(zip(inc['paths'], inc['uploaded_values'])):
                        status = "✅" if uploaded_val == inc['template_value'] else "❌"
                        results.append(f"   {status} {path}: '{uploaded_val}'")
                    results.append("")
            
            # Check for missing or extra paths
            missing_paths = set(template_patterns.keys()) - set(uploaded_patterns.keys())
            extra_paths = set(uploaded_patterns.keys()) - set(template_patterns.keys())
            
            if missing_paths:
                results.append("\n🚫 MISSING ELEMENTS:")
                for path in sorted(missing_paths):
                    results.append(f"   - {path} (was: '{template_patterns[path]}')")
            
            if extra_paths:
                results.append("\n➕ EXTRA ELEMENTS:")
                for path in sorted(extra_paths):
                    results.append(f"   + {path}: '{uploaded_patterns[path]}'")
            
            # Value changes (same path, different value)
            value_changes = []
            for path in template_patterns:
                if path in uploaded_patterns:
                    if template_patterns[path] != uploaded_patterns[path]:
                        value_changes.append((path, template_patterns[path], uploaded_patterns[path]))
            
            if value_changes:
                results.append(f"\n🔄 VALUE CHANGES ({len(value_changes)} total):")
                for path, old_val, new_val in value_changes:
                    results.append(f"   {path}: '{old_val}' → '{new_val}'")
            
            if not inconsistencies and not missing_paths and not extra_paths and not value_changes:
                results.append("✅ Files have identical structure and consistent patterns!")
            
            return "\n".join(results)
            
        except ET.ParseError as e:
            return f"XML parsing error: {e}"
        except Exception as e:
            return f"Error: {e}"

def main():
    checker = XMLPatternChecker()
    
    print("XML Pattern Checker")
    print("=" * 30)
    print(f"Found {len(checker.templates)} XML template files:")
    for key, file in checker.templates.items():
        print(f"  - {key} ({file})")
    
    template_type = input("\nSelect template (enter key name): ").strip()
    uploaded_file = input("Enter path to file to compare: ").strip()
    
    result = checker.compare_files(template_type, uploaded_file)
    print("\n" + result)

if __name__ == "__main__":
    main()