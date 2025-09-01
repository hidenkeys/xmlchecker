#!/usr/bin/env python3
import http.server
import socketserver
import xml.etree.ElementTree as ET
from collections import defaultdict
import os
import json

class XMLPatternChecker:
    def get_xml_templates(self):
        templates = {}
        for file in os.listdir('.'):
            if file.endswith('.xml'):
                key = file.replace('.xml', '')
                templates[key] = file
        return templates
    
    def get_xpath(self, element, root):
        path_parts = []
        current = element
        
        while current is not None and current != root:
            tag = current.tag.split('}')[-1] if '}' in current.tag else current.tag
            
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
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        patterns = {}
        value_groups = defaultdict(list)
        
        for elem in root.iter():
            if elem.text and elem.text.strip():
                path = self.get_xpath(elem, root)
                value = elem.text.strip()
                patterns[path] = value
                value_groups[value].append(path)
        
        return patterns, value_groups
    
    def compare_files(self, template_file, uploaded_content):
        try:
            with open('temp_upload.xml', 'w') as f:
                f.write(uploaded_content)
            
            template_patterns, template_groups = self.extract_patterns(template_file)
            uploaded_patterns, uploaded_groups = self.extract_patterns('temp_upload.xml')
            
            html_results = []
            html_results.append(f'<div class="section-title">📊 Analysis Results</div>')
            html_results.append(f'<p><strong>Template:</strong> {template_file}</p>')
            
            inconsistencies = []
            
            for value, paths in template_groups.items():
                if len(paths) > 1:
                    uploaded_values = []
                    for path in paths:
                        if path in uploaded_patterns:
                            uploaded_values.append(uploaded_patterns[path])
                        else:
                            uploaded_values.append("MISSING")
                    
                    unique_uploaded = set(uploaded_values)
                    if len(unique_uploaded) > 1:
                        inconsistencies.append({
                            'template_value': value,
                            'paths': paths,
                            'uploaded_values': uploaded_values
                        })
            
            if inconsistencies:
                html_results.append('<div class="section">')
                html_results.append('<div class="section-title">⚠️ Pattern Inconsistencies</div>')
                
                for inc in inconsistencies:
                    html_results.append('<div class="inconsistency">')
                    html_results.append(f'<div><strong>Template Value:</strong> <span class="value">{inc["template_value"]}</span></div>')
                    html_results.append('<div style="margin-top: 10px;"><strong>Locations with different values:</strong></div>')
                    
                    for path, uploaded_val in zip(inc['paths'], inc['uploaded_values']):
                        status_class = "status-ok" if uploaded_val == inc['template_value'] else "status-error"
                        icon = "✅" if uploaded_val == inc['template_value'] else "❌"
                        html_results.append(f'<div style="margin: 5px 0;"><span class="{status_class}">{icon}</span> <span class="path">{path}</span>: <span class="value">{uploaded_val}</span></div>')
                    html_results.append('</div>')
                html_results.append('</div>')
            
            missing_paths = set(template_patterns.keys()) - set(uploaded_patterns.keys())
            extra_paths = set(uploaded_patterns.keys()) - set(template_patterns.keys())
            
            if missing_paths:
                html_results.append('<div class="section">')
                html_results.append(f'<div class="section-title">🚫 Missing Elements ({len(missing_paths)})</div>')
                html_results.append('<div class="missing">')
                for path in sorted(missing_paths):
                    html_results.append(f'<div class="path">{path}</div>')
                html_results.append('</div></div>')
            
            if extra_paths:
                html_results.append('<div class="section">')
                html_results.append(f'<div class="section-title">➕ Extra Elements ({len(extra_paths)})</div>')
                html_results.append('<div class="extra">')
                for path in sorted(extra_paths):
                    html_results.append(f'<div class="path">{path}</div>')
                html_results.append('</div></div>')
            
            value_changes = []
            for path in template_patterns:
                if path in uploaded_patterns:
                    if template_patterns[path] != uploaded_patterns[path]:
                        value_changes.append((path, template_patterns[path], uploaded_patterns[path]))
            
            if value_changes:
                html_results.append('<div class="section">')
                html_results.append(f'<div class="section-title">🔄 Value Changes ({len(value_changes)})</div>')
                html_results.append('<div class="change">')
                for path, old_val, new_val in value_changes:
                    html_results.append(f'<div style="margin: 8px 0;"><span class="path">{path}</span><br><strong>From:</strong> <span class="value">{old_val}</span><br><strong>To:</strong> <span class="value">{new_val}</span></div>')
                html_results.append('</div></div>')
            
            if not inconsistencies and not missing_paths and not extra_paths and not value_changes:
                html_results.append('<div class="success">✅ <strong>Perfect Match!</strong> Files have identical structure and consistent patterns.</div>')
            
            if os.path.exists('temp_upload.xml'):
                os.remove('temp_upload.xml')
            
            return "".join(html_results)
            
        except Exception as e:
            return f'<div class="inconsistency"><strong>Error:</strong> {e}</div>'

class XMLCheckerHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            checker = XMLPatternChecker()
            templates = checker.get_xml_templates()
            
            html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>XML Pattern Checker</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; background: #f8f9fa; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px 0; text-align: center; }}
        .container {{ max-width: 900px; margin: 0 auto; padding: 20px; }}
        .card {{ background: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); padding: 25px; margin-bottom: 20px; }}
        .form-group {{ margin-bottom: 20px; }}
        label {{ display: block; margin-bottom: 8px; font-weight: 600; color: #333; }}
        select, input {{ width: 100%; padding: 12px; border: 2px solid #e1e5e9; border-radius: 6px; font-size: 14px; }}
        select:focus, input:focus {{ outline: none; border-color: #667eea; }}
        button {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border: none; padding: 12px 30px; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: 600; transition: transform 0.2s; }}
        button:hover {{ transform: translateY(-2px); }}
        .upload-area {{ border: 2px dashed #667eea; border-radius: 10px; padding: 30px; text-align: center; margin: 10px 0; background: #f8f9ff; transition: all 0.3s; }}
        .upload-area:hover {{ background: #f0f2ff; border-color: #5a67d8; }}
        .upload-area input {{ border: none; background: none; }}
        #results {{ background: white; border-radius: 10px; padding: 20px; margin-top: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .section {{ margin-bottom: 25px; }}
        .section-title {{ font-size: 18px; font-weight: 600; color: #2d3748; margin-bottom: 15px; padding-bottom: 8px; border-bottom: 2px solid #e2e8f0; }}
        .inconsistency {{ background: #fed7d7; border-left: 4px solid #e53e3e; padding: 15px; margin: 10px 0; border-radius: 6px; }}
        .missing {{ background: #fef5e7; border-left: 4px solid #dd6b20; padding: 15px; margin: 10px 0; border-radius: 6px; }}
        .extra {{ background: #e6fffa; border-left: 4px solid #38b2ac; padding: 15px; margin: 10px 0; border-radius: 6px; }}
        .change {{ background: #ebf8ff; border-left: 4px solid #3182ce; padding: 15px; margin: 10px 0; border-radius: 6px; }}
        .success {{ background: #f0fff4; border-left: 4px solid #38a169; padding: 15px; margin: 10px 0; border-radius: 6px; color: #2f855a; }}
        .path {{ font-family: 'Courier New', monospace; background: #f7fafc; padding: 4px 8px; border-radius: 4px; font-size: 12px; }}
        .value {{ font-weight: 600; color: #2d3748; }}
        .status-ok {{ color: #38a169; }}
        .status-error {{ color: #e53e3e; }}
    </style>
</head>
<body>
    <div class="header">
        <h1 style="margin: 0; font-size: 28px;">XML Pattern Checker</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.9;">Compare XML files and analyze structural patterns</p>
    </div>
    
    <div class="container">
        <div class="card">
            <form id="compareForm">
                <div class="form-group">
                    <label>Select Template File:</label>
                    <select id="template" required>
                        <option value="">Choose a template file...</option>
                        {''.join([f'<option value="{file}">{key}</option>' for key, file in templates.items()])}
                    </select>
                </div>
                
                <div class="form-group">
                    <label>Upload XML File to Compare:</label>
                    <div class="upload-area">
                        <input type="file" id="xmlFile" accept=".xml" required>
                        <p style="margin: 0; color: #667eea; font-weight: 500;">📁 Click to select XML file or drag and drop</p>
                    </div>
                </div>
                
                <button type="submit">🔍 Compare Files</button>
            </form>
        </div>
        
        <div id="results"></div>
    </div>

    <script>
        document.getElementById('compareForm').onsubmit = function(e) {{
            e.preventDefault();
            
            const template = document.getElementById('template').value;
            const fileInput = document.getElementById('xmlFile');
            const file = fileInput.files[0];
            
            if (!template || !file) {{
                alert('Please select both template and file');
                return;
            }}
            
            const reader = new FileReader();
            reader.onload = function(e) {{
                const data = {{
                    template: template,
                    content: e.target.result
                }};
                
                fetch('/compare', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json'
                    }},
                    body: JSON.stringify(data)
                }})
                .then(response => response.text())
                .then(data => {{
                    document.getElementById('results').innerHTML = data;
                }})
                .catch(error => {{
                    document.getElementById('results').textContent = 'Error: ' + error;
                }});
            }};
            reader.readAsText(file);
        }};
    </script>
</body>
</html>
            """
            self.wfile.write(html.encode())
        else:
            super().do_GET()
    
    def do_POST(self):
        if self.path == '/compare':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            try:
                data = json.loads(post_data)
                template = data.get('template')
                content = data.get('content')
                
                checker = XMLPatternChecker()
                result = checker.compare_files(template, content)
                
                self.send_response(200)
                self.send_header('Content-type', 'text/plain')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(result.encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'text/plain')
                self.end_headers()
                self.wfile.write(f'Error: {e}'.encode())

if __name__ == "__main__":
    import os
    PORT = int(os.environ.get('PORT', 8000))
    HOST = os.environ.get('HOST', '0.0.0.0')
    
    try:
        with socketserver.TCPServer((HOST, PORT), XMLCheckerHandler) as httpd:
            print(f"XML Pattern Checker running at http://{HOST}:{PORT}")
            print("Server is ready to accept connections")
            httpd.serve_forever()
    except OSError as e:
        print(f"Error starting server: {e}")
        print(f"Trying alternative port...")
        PORT = PORT + 1
        with socketserver.TCPServer((HOST, PORT), XMLCheckerHandler) as httpd:
            print(f"XML Pattern Checker running at http://{HOST}:{PORT}")
            print("Server is ready to accept connections")
            httpd.serve_forever()