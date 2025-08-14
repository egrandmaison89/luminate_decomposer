# Luminate Online PageBuilder Decomposer

A Python tool that automatically decomposes Luminate Online PageBuilders into organized, hierarchical file structures for easier development and maintenance.

## Overview

When working with Luminate Online PageBuilders, developers often need to edit complex nested components that reference each other through S51 tags. This tool solves that problem by:

1. **Fetching** the complete PageBuilder structure from Luminate Online
2. **Analyzing** all nested dependencies automatically  
3. **Reconstructing** the original S51 tag structure you see when editing
4. **Organizing** components in a logical hierarchy that mirrors their actual relationships

## What This Tool Does

### Before: Complex Nested Structure
- One large PageBuilder with rendered HTML content
- Hidden dependencies between components
- Difficult to understand what references what

### After: Clean Development Environment
```
your_pagebuilder_hierarchical_workflow/
├── your_pagebuilder.html              # Main file with S51 tags
├── components/                        # Direct dependencies only
│   ├── component_a.html
│   ├── component_b.html  
│   ├── component_a_components/        # Nested dependencies
│   │   ├── sub_component_1.html
│   │   └── sub_component_2.html
│   └── component_b_components/
│       └── sub_component_3.html
├── docs/                              # Complete documentation
│   ├── hierarchy_map.md
│   └── file_locations.md
└── README.md
```

## Prerequisites

- **Python 3.6+**
- **Internet connection** (to fetch PageBuilders from Luminate Online)
- **Access to your Luminate Online site** (the script fetches from public URLs)

## Installation

1. **Download the script**:
   ```bash
   curl -O https://raw.githubusercontent.com/egrandmaison89/luminate_decomposer/refs/heads/master/luminate_pagebuilder_decomposer.py
   ```
   
   Or simply copy the `luminate_pagebuilder_decomposer.py` file to your local machine.

2. **Install required Python packages**:
   ```bash
   pip install requests
   ```

3. **Make the script executable** (optional):
   ```bash
   chmod +x luminate_pagebuilder_decomposer.py
   ```

## Usage

### Basic Usage
```bash
python3 luminate_pagebuilder_decomposer.py <pagename>
```

### Examples
```bash
# Decompose a PageBuilder called "imaginedisplay_cancer"
python3 luminate_pagebuilder_decomposer.py imaginedisplay_cancer

# Specify a custom output directory
python3 luminate_pagebuilder_decomposer.py imaginedisplay_cancer ./my_custom_folder
```

### Configuration

By default, the script fetches from `https://danafarber.jimmyfund.org`. To use with a different Luminate Online site, edit the `base_url` in the script:

```python
class HierarchicalLuminateWorkflow:
    def __init__(self, base_url: str = "https://your-site.org"):
        # ... rest of the code
```

## How It Works

### 1. Discovery Phase
The script fetches the PageBuilder with debug information enabled (`s_debug=true`) to see all the HTML comments that show nested relationships:

```html
<!-- Begin content from page: component_name -->
<div>Rendered content here...</div>
<!-- End of page content from page: component_name -->
```

### 2. Hierarchy Mapping
It recursively discovers all nested PageBuilders by following these debug comments, building a complete dependency tree.

### 3. File Organization
- **Top level**: Only components directly referenced by S51 tags in the main PageBuilder
- **Nested levels**: Components organized under their parent in `[parent]_components/` folders
- **Clean separation**: Each component gets its own HTML file

### 4. Documentation Generation
Automatically creates:
- **Hierarchy maps** showing the complete dependency tree
- **File location guides** for easy navigation
- **Development workflow instructions**

## Output Structure

### Main PageBuilder File
Contains only S51 tags, matching exactly what you see when editing in Luminate Online:
```html
[[S51:reus_dm_global_stylesheet]]
[[S51:reus_dm_imaginedisplay_stylesheet]]
<div>Your static HTML content</div>
[[S51:reus_supporthelps_container]]
```

### Component Files
Each component is saved as clean HTML without debug comments, ready for editing.

### Documentation
- `README.md` - Overview and navigation guide
- `docs/hierarchy_map.md` - Complete dependency tree
- `docs/file_locations.md` - Quick reference for finding files

## Development Workflow

1. **Run the decomposer** on your PageBuilder
2. **Edit components** at their appropriate nesting level
3. **Upload changes** back to Luminate Online
4. **Test** on your live page

### Finding Components
- **Direct dependencies**: Check `components/` folder
- **Nested dependencies**: Look in `[parent]_components/` subfolders
- **Use documentation**: Refer to `docs/file_locations.md` for quick lookups

## Troubleshooting

### Common Issues

**"Error fetching [pagename]"**
- Check that the PageBuilder name is correct
- Ensure the PageBuilder exists and is published
- Verify your internet connection

**"Could not fetch debug HTML"**
- The PageBuilder might not exist
- Check that `s_debug=true` is supported on your Luminate Online instance
- Verify the base URL is correct for your site

**Empty components folder**
- The main PageBuilder might not contain any S51 tags
- Check that the PageBuilder has nested components

### Getting Help

1. Check the generated `README.md` in your output folder for PageBuilder-specific guidance
2. Review the `docs/hierarchy_map.md` to understand the component relationships
3. Use the `docs/file_locations.md` for quick file navigation

## Contributing

This tool was developed for Dana-Farber Cancer Institute's Luminate Online implementation but can be adapted for any Luminate Online site.

### Customization Options

**Change the base URL**:
```python
workflow = HierarchicalLuminateWorkflow("https://your-site.org")
```

**Modify URL patterns**:
Edit the `debug_url_template` and `clean_url_template` in the class constructor.

**Add custom component categorization**:
Modify the `_get_pagebuilder_purpose()` and `_get_pagebuilder_type()` methods.

## License

This project is open source. Feel free to use, modify, and distribute as needed.

---

**Happy PageBuilder development! 🚀** 