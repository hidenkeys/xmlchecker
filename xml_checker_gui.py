#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import xml.etree.ElementTree as ET
from collections import defaultdict
import os

class XMLPatternCheckerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("XML Pattern Checker")
        self.root.geometry("800x600")
        
        # Auto-detect all XML files as templates
        self.templates = self.get_xml_templates()
        
        self.setup_ui()
    
    def get_xml_templates(self):
        """Auto-detect all XML files in current directory as templates"""
        templates = {}
        for file in os.listdir('.'):
            if file.endswith('.xml'):
                # Use filename without extension as key
                key = file.replace('.xml', '')
                templates[key] = file
        return templates
    
    def setup_ui(self):
        # Template selection
        frame1 = ttk.Frame(self.root, padding="10")
        frame1.pack(fill=tk.X)
        
        ttk.Label(frame1, text="Select Template File:").pack(anchor=tk.W)
        self.template_var = tk.StringVar()
        template_options = [f"{key} ({file})" for key, file in self.templates.items()]
        self.template_combo = ttk.Combobox(frame1, textvariable=self.template_var, 
                                          values=template_options, state="readonly")
        self.template_combo.pack(fill=tk.X, pady=5)
        
        # File selection
        frame2 = ttk.Frame(self.root, padding="10")
        frame2.pack(fill=tk.X)
        
        ttk.Label(frame2, text="Select File to Compare:").pack(anchor=tk.W)
        file_frame = ttk.Frame(frame2)
        file_frame.pack(fill=tk.X, pady=5)
        
        self.file_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_var)
        self.file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(file_frame, text="Browse", command=self.browse_file).pack(side=tk.RIGHT, padx=(5,0))
        
        # Compare button
        ttk.Button(frame2, text="Compare Files", command=self.compare_files).pack(pady=10)
        
        # Results area
        frame3 = ttk.Frame(self.root, padding="10")
        frame3.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame3, text="Results:").pack(anchor=tk.W)
        self.results_text = scrolledtext.ScrolledText(frame3, wrap=tk.WORD)
        self.results_text.pack(fill=tk.BOTH, expand=True, pady=5)
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select XML file to compare",
            filetypes=[("XML files", "*.xml"), ("All files", "*.*")]
        )
        if filename:
            self.file_var.set(filename)
    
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
    
    def compare_files(self):
        template_selection = self.template_var.get()
        uploaded_file = self.file_var.get()
        
        if not template_selection:
            messagebox.showerror("Error", "Please select a template file")
            return
        
        if not uploaded_file:
            messagebox.showerror("Error", "Please select a file to compare")
            return
        
        # Extract template key from selection
        template_key = template_selection.split(' (')[0]
        template_file = self.templates[template_key]
        if not os.path.exists(template_file):
            messagebox.showerror("Error", f"Template file {template_file} not found")
            return
        
        if not os.path.exists(uploaded_file):
            messagebox.showerror("Error", f"File {uploaded_file} not found")
            return
        
        try:
            # Extract patterns from both files
            template_patterns, template_groups = self.extract_patterns(template_file)
            uploaded_patterns, uploaded_groups = self.extract_patterns(uploaded_file)
            
            results = []
            results.append(f"=== PATTERN ANALYSIS ===")
            results.append(f"Template: {template_file}")
            results.append(f"Comparing: {os.path.basename(uploaded_file)}")
            results.append("")
            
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
                results.append("🔍 PATTERN INCONSISTENCIES:")
                results.append("=" * 40)
                
                for inc in inconsistencies:
                    results.append(f"\nTemplate had consistent value: '{inc['template_value']}'")
                    results.append("Uploaded file has different values:")
                    
                    for path, uploaded_val in zip(inc['paths'], inc['uploaded_values']):
                        status = "✅" if uploaded_val == inc['template_value'] else "❌"
                        results.append(f"  {status} {path}: '{uploaded_val}'")
            
            # Check for missing or extra paths
            missing_paths = set(template_patterns.keys()) - set(uploaded_patterns.keys())
            extra_paths = set(uploaded_patterns.keys()) - set(template_patterns.keys())
            
            if missing_paths:
                results.append(f"\n🚫 MISSING ELEMENTS ({len(missing_paths)}):")
                for path in sorted(missing_paths):
                    results.append(f"  - {path}")
            
            if extra_paths:
                results.append(f"\n➕ EXTRA ELEMENTS ({len(extra_paths)}):")
                for path in sorted(extra_paths):
                    results.append(f"  + {path}")
            
            # Value changes
            value_changes = []
            for path in template_patterns:
                if path in uploaded_patterns:
                    if template_patterns[path] != uploaded_patterns[path]:
                        value_changes.append((path, template_patterns[path], uploaded_patterns[path]))
            
            if value_changes:
                results.append(f"\n🔄 VALUE CHANGES ({len(value_changes)}):")
                for path, old_val, new_val in value_changes[:10]:  # Show first 10
                    results.append(f"  {path}: '{old_val}' → '{new_val}'")
                if len(value_changes) > 10:
                    results.append(f"  ... and {len(value_changes) - 10} more changes")
            
            if not inconsistencies and not missing_paths and not extra_paths and not value_changes:
                results.append("✅ Files have identical structure and consistent patterns!")
            
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(1.0, "\n".join(results))
            
        except ET.ParseError as e:
            messagebox.showerror("XML Error", f"XML parsing error: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")
            
        # Refresh templates in case new files were added
        self.refresh_templates()
    
    def refresh_templates(self):
        """Refresh the template list"""
        old_selection = self.template_var.get()
        self.templates = self.get_xml_templates()
        template_options = [f"{key} ({file})" for key, file in self.templates.items()]
        self.template_combo['values'] = template_options
        
        # Try to maintain selection if still valid
        if old_selection in template_options:
            self.template_var.set(old_selection)

if __name__ == "__main__":
    root = tk.Tk()
    app = XMLPatternCheckerGUI(root)
    
    # Show available templates on startup
    if app.templates:
        print(f"Found {len(app.templates)} XML template files:")
        for key, file in app.templates.items():
            print(f"  - {key}: {file}")
    
    root.mainloop()