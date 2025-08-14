#!/usr/bin/env python3
"""
Hierarchical Luminate Online PageBuilder Workflow Manager

This script creates a hierarchical folder structure that mirrors the actual
PageBuilder nesting relationships:
- Top level: Only S51 tags directly referenced in main PageBuilder  
- Nested levels: Components organized under their parent PageBuilders
"""

import re
import requests
import os
import sys
import shutil
import json
from datetime import datetime
from typing import Dict, List, Tuple, Set, Optional
from urllib.parse import urljoin
from collections import defaultdict

class HierarchicalLuminateWorkflow:
    def __init__(self, base_url: str = "https://danafarber.jimmyfund.org"):
        self.base_url = base_url
        self.debug_url_template = f"{base_url}/site/SPageServer/?pagename={{pagename}}&s_debug=true&pgwrap=n"
        self.clean_url_template = f"{base_url}/site/SPageServer/?pagename={{pagename}}&pgwrap=n"
        self.hierarchy = defaultdict(list)  # parent -> [children]
        self.all_pagebuilders = set()
        
    def fetch_debug_html(self, pagename: str) -> str:
        """Fetch the debug version of a PageBuilder"""
        url = self.debug_url_template.format(pagename=pagename)
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {pagename}: {e}")
            return ""
    
    def fetch_clean_html(self, pagename: str) -> str:
        """Fetch the clean version (no debug) of a PageBuilder"""
        url = self.clean_url_template.format(pagename=pagename)
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching clean version of {pagename}: {e}")
            return ""
    
    def extract_direct_s51_tags(self, html_content: str) -> List[str]:
        """Extract S51 tags directly from HTML content (not from debug comments)"""
        pattern = r'\[\[S51:([^\]]+)\]\]'
        matches = re.findall(pattern, html_content)
        return [match.strip() for match in matches]
    
    def extract_pagebuilders_from_debug(self, debug_html: str) -> List[str]:
        """Extract all PageBuilder names from debug HTML comments"""
        pattern = r'<!-- Begin content from page: ([^>]+?) -->'
        matches = re.findall(pattern, debug_html)
        pagebuilders = []
        for match in matches:
            clean_name = match.strip().rstrip(' -')
            if clean_name and clean_name not in pagebuilders:
                pagebuilders.append(clean_name)
        return pagebuilders
    
    def extract_content_blocks(self, debug_html: str) -> Dict[str, str]:
        """Extract content blocks between debug comments"""
        content_blocks = {}
        pattern = r'<!-- Begin content from page: ([^>]+?) -->(.*?)<!-- End of page content from page: \1 -->'
        matches = re.findall(pattern, debug_html, re.DOTALL)
        
        for pagename, content in matches:
            clean_name = pagename.strip().rstrip(' -')
            content = content.strip()
            content_blocks[clean_name] = content
            
        return content_blocks
    
    def reconstruct_with_s51_tags(self, main_pagename: str, debug_html: str, content_blocks: Dict[str, str]) -> str:
        """Reconstruct the HTML with S51 tags instead of rendered content"""
        reconstructed = debug_html
        
        for pagename, content in content_blocks.items():
            if content.strip():
                block_pattern = re.escape(f'<!-- Begin content from page: {pagename}') + r'[^>]*?-->' + \
                               r'(.*?)' + \
                               re.escape(f'<!-- End of page content from page: {pagename}') + r'[^>]*?-->'
                
                s51_tag = f"[[S51:{pagename}]]"
                reconstructed = re.sub(block_pattern, s51_tag, reconstructed, flags=re.DOTALL)
        
        # Clean up remaining debug comments
        reconstructed = re.sub(r'<!-- Begin content from page: [^>]*? -->', '', reconstructed)
        reconstructed = re.sub(r'<!-- End of page content from page: [^>]*? -->', '', reconstructed)
        reconstructed = re.sub(r'\n\s*\n\s*\n+', '\n\n', reconstructed)
        
        return reconstructed.strip()
    
    def build_hierarchy_map(self, main_pagename: str) -> Dict[str, List[str]]:
        """Build a complete hierarchy map of PageBuilder relationships"""
        hierarchy = defaultdict(list)
        processed = set()
        to_process = [(main_pagename, None)]  # (pagename, parent)
        
        print(f"🔍 Building hierarchy map starting from '{main_pagename}'...")
        
        while to_process:
            current, parent = to_process.pop(0)
            if current in processed:
                continue
                
            processed.add(current)
            self.all_pagebuilders.add(current)
            
            print(f"📋 Processing: {current} (parent: {parent or 'ROOT'})")
            
            # Fetch debug HTML to find what this PageBuilder references
            debug_html = self.fetch_debug_html(current)
            if not debug_html:
                continue
            
            # Find direct children from debug comments
            children = self.extract_pagebuilders_from_debug(debug_html)
            
            # Add to hierarchy
            if children:
                hierarchy[current].extend(children)
                print(f"  └─ Found {len(children)} children: {', '.join(children[:3])}{'...' if len(children) > 3 else ''}")
                
                # Queue children for processing
                for child in children:
                    if child not in processed:
                        to_process.append((child, current))
            
        return dict(hierarchy)
    
    def create_hierarchical_structure(self, main_pagename: str, output_dir: str = None) -> Dict[str, str]:
        """Create a hierarchical workflow structure"""
        if output_dir is None:
            output_dir = f"{main_pagename}_hierarchical_workflow"
        
        # Clean up and create output directory
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
        os.makedirs(output_dir)
        os.makedirs(f"{output_dir}/docs")
        
        print(f"🏗️  Creating hierarchical workflow for '{main_pagename}'...")
        
        # Build the complete hierarchy map
        hierarchy = self.build_hierarchy_map(main_pagename)
        
        # Get main PageBuilder content
        main_debug_html = self.fetch_debug_html(main_pagename)
        if not main_debug_html:
            print(f"❌ Could not fetch debug HTML for {main_pagename}")
            return {}
        
        # Extract and reconstruct main PageBuilder
        main_content_blocks = self.extract_content_blocks(main_debug_html)
        reconstructed_main = self.reconstruct_with_s51_tags(main_pagename, main_debug_html, main_content_blocks)
        
        # Save main PageBuilder
        main_file = f"{output_dir}/{main_pagename}.html"
        with open(main_file, 'w', encoding='utf-8') as f:
            f.write(reconstructed_main)
        print(f"📄 Created main file: {main_file}")
        
        # Get direct children of main PageBuilder (only those referenced via S51 tags in the reconstructed file)
        main_direct_children = self.extract_direct_s51_tags(reconstructed_main)
        
        # Create hierarchical component structure
        created_files = {main_pagename: main_file}
        
        # Create top-level components folder
        if main_direct_children:
            os.makedirs(f"{output_dir}/components")
            print(f"📁 Creating top-level components ({len(main_direct_children)} items)")
            
            for component in main_direct_children:
                created_files.update(self._create_component_hierarchy(
                    component, hierarchy, f"{output_dir}/components", level=1
                ))
        
        # Create comprehensive documentation
        self._create_hierarchical_docs(output_dir, main_pagename, hierarchy, main_content_blocks)
        
        print(f"✅ Hierarchical workflow created in: {output_dir}")
        print(f"📊 Total files created: {len(created_files)}")
        print(f"🌳 Hierarchy levels: {self._calculate_max_depth(hierarchy, main_pagename)}")
        
        return created_files
    
    def create_hierarchical_structure_with_upload_prep(self, main_pagename: str, output_dir: str = None) -> Tuple[Dict[str, str], str]:
        """Create hierarchical structure and prepare upload manifest for secure uploader"""
        # Run the existing decomposer
        created_files = self.create_hierarchical_structure(main_pagename, output_dir)
        
        if not created_files:
            return created_files, ""
        
        # Calculate upload order (dependencies first)
        upload_order = self._calculate_upload_order(created_files, main_pagename)
        
        # Create upload manifest
        manifest = {
            "pagename": main_pagename,
            "files": created_files,
            "upload_order": upload_order,
            "timestamp": datetime.now().isoformat(),
            "total_files": len(created_files),
            "decomposer_version": "1.0.0"
        }
        
        if output_dir is None:
            output_dir = f"{main_pagename}_hierarchical_workflow"
        
        manifest_path = f"{output_dir}/upload_manifest.json"
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"📋 Upload manifest created: {manifest_path}")
        print(f"\n🔒 To upload changes securely:")
        print(f"   1. Copy this folder to your private repository")
        print(f"   2. Configure credentials in private repo")
        print(f"   3. Run: python secure_upload.py upload {manifest_path}")
        print(f"\n⚠️  Remember: Keep credentials in the private repo only!")
        
        return created_files, manifest_path
    
    def _calculate_upload_order(self, created_files: Dict[str, str], main_pagename: str) -> List[str]:
        """Calculate optimal upload order (leaf components first, then parents)"""
        # For now, use reverse order - upload leaves first, main page last
        # This ensures S51 tags reference existing content
        upload_order = []
        
        # Add all components except main page
        for pagename in created_files.keys():
            if pagename != main_pagename:
                upload_order.append(pagename)
        
        # Add main page last
        if main_pagename in created_files:
            upload_order.append(main_pagename)
        
        return upload_order
    
    def _create_component_hierarchy(self, pagename: str, hierarchy: Dict[str, List[str]], 
                                  parent_path: str, level: int = 1) -> Dict[str, str]:
        """Recursively create component hierarchy"""
        created_files = {}
        indent = "  " * level
        
        print(f"{indent}📥 Processing: {pagename} (level {level})")
        
        # Fetch and save the component
        # Check if this component has children - if so, we need to reconstruct with S51 tags
        children = hierarchy.get(pagename, [])
        
        if children:
            # Component has nested dependencies, so fetch debug HTML and reconstruct with S51 tags
            debug_html = self.fetch_debug_html(pagename)
            if debug_html:
                content_blocks = self.extract_content_blocks(debug_html)
                reconstructed_html = self.reconstruct_with_s51_tags(pagename, debug_html, content_blocks)
                component_file = f"{parent_path}/{pagename}.html"
                with open(component_file, 'w', encoding='utf-8') as f:
                    f.write(reconstructed_html)
                created_files[pagename] = component_file
                print(f"{indent}🔄 Reconstructed with S51 tags ({len(content_blocks)} nested components)")
            else:
                print(f"{indent}⚠️  Could not fetch debug HTML for {pagename}")
                return created_files
        else:
            # Component has no children, so use clean HTML
            clean_html = self.fetch_clean_html(pagename)
            if clean_html:
                component_file = f"{parent_path}/{pagename}.html"
                with open(component_file, 'w', encoding='utf-8') as f:
                    f.write(clean_html)
                created_files[pagename] = component_file
            else:
                print(f"{indent}⚠️  Could not fetch clean HTML for {pagename}")
                return created_files
        if children:
            # Create subfolder for children
            children_dir = f"{parent_path}/{pagename}_components"
            os.makedirs(children_dir, exist_ok=True)
            print(f"{indent}📁 Created subfolder: {children_dir} ({len(children)} children)")
            
            # Recursively process children
            for child in children:
                created_files.update(self._create_component_hierarchy(
                    child, hierarchy, children_dir, level + 1
                ))
        
        return created_files
    
    def _calculate_max_depth(self, hierarchy: Dict[str, List[str]], start: str, current_depth: int = 0) -> int:
        """Calculate the maximum depth of the hierarchy"""
        children = hierarchy.get(start, [])
        if not children:
            return current_depth
        
        max_child_depth = current_depth
        for child in children:
            child_depth = self._calculate_max_depth(hierarchy, child, current_depth + 1)
            max_child_depth = max(max_child_depth, child_depth)
        
        return max_child_depth
    
    def _create_hierarchical_docs(self, output_dir: str, main_pagename: str, 
                                hierarchy: Dict[str, List[str]], content_blocks: Dict[str, str]):
        """Create documentation for the hierarchical structure"""
        
        # Main README
        max_depth = self._calculate_max_depth(hierarchy, main_pagename)
        readme_content = f"""# {main_pagename.title()} - Hierarchical PageBuilder Workflow

## Overview
This directory contains the complete hierarchical structure for the `{main_pagename}` PageBuilder and all its nested dependencies.

## Hierarchical Structure
The components are organized to reflect their actual nesting relationships:

### Level 0: Main PageBuilder
- `{main_pagename}.html` - The main PageBuilder with S51 tags

### Level 1: Direct Components
Components directly referenced by the main PageBuilder:
{chr(10).join([f"- `components/{comp}.html`" for comp in hierarchy.get(main_pagename, [])])}

### Nested Levels (2-{max_depth})
Each component may have its own subfolder containing its dependencies:
```
components/
├── component_name.html           # The component file
└── component_name_components/    # Subfolder for nested dependencies
    ├── nested_component1.html
    ├── nested_component2.html
    └── nested_component2_components/  # Even deeper nesting
        └── deep_component.html
```

## Navigation Guide

### Finding a Component
1. **Direct dependencies**: Check `components/` folder
2. **Nested dependencies**: Look in `[parent_component]_components/` folders
3. **Deep nesting**: Follow the folder hierarchy

### Understanding Relationships
- Each folder represents a PageBuilder and its direct dependencies
- S51 tags in a file correspond to HTML files in that folder or subfolders
- The deeper the nesting, the more specialized the component

## Hierarchy Statistics
- **Total PageBuilders**: {len(self.all_pagebuilders)}
- **Maximum nesting depth**: {max_depth} levels
- **Direct components**: {len(hierarchy.get(main_pagename, []))}

## Development Workflow

1. **Edit Main Structure**: Modify `{main_pagename}.html`
2. **Edit Direct Components**: Modify files in `components/`
3. **Edit Nested Components**: Navigate to appropriate subfolder
4. **Upload Changes**: Upload modified PageBuilders to Luminate Online
5. **Test**: Verify changes on the live page

## S51 Tag Reference (Direct Only)
The main PageBuilder directly references:
{chr(10).join([f"- `[[S51:{comp}]]` → `components/{comp}.html`" for comp in sorted(content_blocks.keys())])}
"""
        
        with open(f"{output_dir}/README.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        # Hierarchy Map Documentation
        hierarchy_content = f"""# Hierarchy Map for {main_pagename}

## Complete PageBuilder Hierarchy

This document shows the complete nesting structure of all PageBuilders.

### Tree Structure
```
{main_pagename} (ROOT)
{self._generate_tree_view(hierarchy, main_pagename, "", set())}```

## Detailed Hierarchy

"""
        
        def describe_component(name: str, level: int = 0) -> str:
            indent = "  " * level
            children = hierarchy.get(name, [])
            purpose = self._get_pagebuilder_purpose(name)
            pb_type = self._get_pagebuilder_type(name)
            
            desc = f"{indent}### {name}\n"
            desc += f"{indent}- **Purpose**: {purpose}\n"
            desc += f"{indent}- **Type**: {pb_type}\n"
            desc += f"{indent}- **Children**: {len(children)}\n"
            if children:
                desc += f"{indent}- **Direct Dependencies**: {', '.join(children[:5])}\n"
                if len(children) > 5:
                    desc += f"{indent}  (and {len(children) - 5} more...)\n"
            desc += "\n"
            
            return desc
        
        # Add detailed descriptions
        def add_descriptions(name: str, level: int = 0):
            result = describe_component(name, level)
            children = hierarchy.get(name, [])
            for child in children:
                result += add_descriptions(child, level + 1)
            return result
        
        hierarchy_content += add_descriptions(main_pagename)
        
        with open(f"{output_dir}/docs/hierarchy_map.md", 'w', encoding='utf-8') as f:
            f.write(hierarchy_content)
        
        # File Location Reference
        location_content = f"""# File Location Reference for {main_pagename}

## Quick Lookup Table

| PageBuilder Name | File Location | Purpose |
|------------------|---------------|---------|
| `{main_pagename}` | `{main_pagename}.html` | Main PageBuilder |
"""
        
        def add_locations(name: str, path_prefix: str = "components"):
            result = ""
            children = hierarchy.get(name, [])
            for child in children:
                purpose = self._get_pagebuilder_purpose(child)
                file_path = f"{path_prefix}/{child}.html"
                result += f"| `{child}` | `{file_path}` | {purpose} |\n"
                
                # Add nested locations
                child_children = hierarchy.get(child, [])
                if child_children:
                    child_path = f"{path_prefix}/{child}_components"
                    result += add_locations(child, child_path)
            return result
        
        location_content += add_locations(main_pagename)
        location_content += f"""

## Navigation Tips

### Finding Any Component
Use this table to quickly locate any PageBuilder file in the hierarchy.

### Understanding the Pattern
- **Direct components**: `components/[name].html`
- **Nested components**: `components/[parent]_components/[name].html` 
- **Deep nesting**: Follow the pattern: `[parent]_components/[grandparent]_components/...`

### Folder Structure Logic
Each PageBuilder gets:
1. Its own HTML file: `[name].html`
2. A subfolder for its children: `[name]_components/` (if it has children)
"""
        
        with open(f"{output_dir}/docs/file_locations.md", 'w', encoding='utf-8') as f:
            f.write(location_content)
    
    def _generate_tree_view(self, hierarchy: Dict[str, List[str]], node: str, 
                           prefix: str, processed: Set[str], max_depth: int = 10) -> str:
        """Generate a tree view representation of the hierarchy"""
        if node in processed or max_depth <= 0:
            return ""
        
        processed.add(node)
        result = ""
        children = hierarchy.get(node, [])
        
        for i, child in enumerate(children):
            is_last = i == len(children) - 1
            current_prefix = "└── " if is_last else "├── "
            result += f"\n{prefix}{current_prefix}{child}"
            
            next_prefix = prefix + ("    " if is_last else "│   ")
            result += self._generate_tree_view(hierarchy, child, next_prefix, processed, max_depth - 1)
        
        return result
    
    def _get_pagebuilder_purpose(self, pb_name: str) -> str:
        """Get a human-readable purpose for a PageBuilder based on its name"""
        if 'stylesheet' in pb_name.lower():
            return "Stylesheet/CSS definitions"
        elif 'hex_' in pb_name.lower():
            return "Color hex value definition"
        elif 'email' in pb_name.lower() and 'optin' in pb_name.lower():
            return "Email opt-in form"
        elif 'supporthelps' in pb_name.lower():
            return "Support/help content section"
        elif 'js' in pb_name.lower() or 'script' in pb_name.lower():
            return "JavaScript functionality"
        elif 'img' in pb_name.lower() or 'image' in pb_name.lower():
            return "Image content"
        else:
            return "Content component"
    
    def _get_pagebuilder_type(self, pb_name: str) -> str:
        """Get the type of PageBuilder based on its name"""
        if pb_name.startswith('reus_'):
            return "Reusable Component"
        elif 'global' in pb_name.lower():
            return "Global Component"
        elif 'hex_' in pb_name.lower():
            return "Color Variable"
        else:
            return "Standard Component"

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 luminate_pagebuilder_decomposer.py <pagename> [output_directory] [--with-upload-prep]")
        print("Example: python3 luminate_pagebuilder_decomposer.py imaginedisplay_cancer")
        print("Example: python3 luminate_pagebuilder_decomposer.py imaginedisplay_cancer --with-upload-prep")
        sys.exit(1)
    
    pagename = sys.argv[1]
    output_dir = None
    with_upload_prep = False
    
    # Parse arguments
    for i, arg in enumerate(sys.argv[2:], 2):
        if arg == "--with-upload-prep":
            with_upload_prep = True
        elif not arg.startswith("--"):
            output_dir = arg
    
    workflow = HierarchicalLuminateWorkflow()
    
    if with_upload_prep:
        created_files, manifest_path = workflow.create_hierarchical_structure_with_upload_prep(pagename, output_dir)
    else:
        created_files = workflow.create_hierarchical_structure(pagename, output_dir)
        manifest_path = None
    
    if created_files:
        print(f"\n🎉 Successfully created hierarchical workflow!")
        print(f"📁 Main file: {created_files.get(pagename, 'N/A')}")
        print(f"📁 Total components: {len(created_files) - 1}")
        
        if manifest_path:
            print(f"📋 Upload manifest: {manifest_path}")
        
        print(f"\n💡 Next steps:")
        print(f"   1. Explore the hierarchical component structure")
        print(f"   2. Edit components at their appropriate nesting level")
        print(f"   3. Use the documentation to navigate the hierarchy")
        
        if manifest_path:
            print(f"   4. Copy folder to private repo and upload securely")
        else:
            print(f"   4. Upload changes back to Luminate Online")
            print(f"   💡 Tip: Use --with-upload-prep to generate upload manifest")
    else:
        print("❌ Failed to create hierarchical workflow")
        sys.exit(1)

if __name__ == "__main__":
    main() 