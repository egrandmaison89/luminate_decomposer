# Quick Start Guide

Get up and running with the Luminate Online PageBuilder Decomposer in 5 minutes.

## Step 1: Download & Setup

```bash
# Download the script (or copy from this repository)
# Make sure you have Python 3.6+ installed

# Install the required package
pip install requests
```

## Step 2: Configure for Your Site

Edit `luminate_pagebuilder_decomposer.py` line 21 to use your Luminate Online URL:

```python
def __init__(self, base_url: str = "https://YOUR-SITE.org"):
```

## Step 3: Run the Decomposer

```bash
python3 luminate_pagebuilder_decomposer.py your_pagebuilder_name
```

**Example:**
```bash
python3 luminate_pagebuilder_decomposer.py imaginedisplay_cancer
```

## Step 4: Explore Your Results

Your decomposed PageBuilder will be in a new folder:
```
your_pagebuilder_name_hierarchical_workflow/
├── your_pagebuilder_name.html     # Main file with S51 tags
├── components/                    # All component files organized by hierarchy
├── docs/                         # Documentation and navigation guides  
└── README.md                     # Specific guide for this PageBuilder
```

## Step 5: Start Developing

1. **Edit the main structure**: Modify `your_pagebuilder_name.html`
2. **Edit components**: Navigate to the appropriate folder in `components/`
3. **Find files quickly**: Use `docs/file_locations.md` as a reference
4. **Upload back to Luminate**: Copy your changes back to Luminate Online

## That's it! 🎉

You now have a clean, organized development environment for your Luminate Online PageBuilder.

**Need more help?** Check the main `README.md` for detailed documentation. 