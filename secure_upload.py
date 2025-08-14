#!/usr/bin/env python3
"""
Secure Upload Script for Luminate Online PageBuilders

This script provides a command-line interface for securely uploading
PageBuilder content to Luminate Online.
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict

import click
from colorama import Fore, Style, init
from luminate_uploader import SecureLuminateUploader, LuminateUploadError

# Initialize colorama
init()

def load_manifest(manifest_file: str) -> Dict:
    """Load upload manifest file"""
    manifest_path = Path(manifest_file)
    
    if not manifest_path.exists():
        raise click.ClickException(f"Manifest file not found: {manifest_file}")
    
    try:
        with open(manifest_path, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise click.ClickException(f"Invalid JSON in manifest file: {e}")

def print_summary(results: Dict[str, bool], manifest: Dict):
    """Print upload summary"""
    successful = sum(1 for r in results.values() if r)
    failed = len(results) - successful
    total = len(results)
    
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}📊 UPLOAD SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    
    print(f"📁 Project: {Fore.YELLOW}{manifest.get('pagename', 'Unknown')}{Style.RESET_ALL}")
    print(f"⏰ Timestamp: {manifest.get('timestamp', 'Unknown')}")
    print(f"📈 Total PageBuilders: {total}")
    print(f"{Fore.GREEN}✅ Successful: {successful}{Style.RESET_ALL}")
    
    if failed > 0:
        print(f"{Fore.RED}❌ Failed: {failed}{Style.RESET_ALL}")
        print(f"\n{Fore.RED}Failed uploads:{Style.RESET_ALL}")
        for name, success in results.items():
            if not success:
                print(f"  {Fore.RED}❌ {name}{Style.RESET_ALL}")
    
    if successful > 0:
        print(f"\n{Fore.GREEN}Successful uploads:{Style.RESET_ALL}")
        for name, success in results.items():
            if success:
                print(f"  {Fore.GREEN}✅ {name}{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    
    if successful == total:
        print(f"{Fore.GREEN}🎉 All PageBuilders uploaded successfully!{Style.RESET_ALL}")
    elif successful > 0:
        print(f"{Fore.YELLOW}⚠️  Partial success: {successful}/{total} uploads completed{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}💥 All uploads failed. Check credentials and network connection.{Style.RESET_ALL}")

@click.group()
@click.version_option(version="1.0.0", prog_name="Luminate Secure Uploader")
def cli():
    """
    Secure Luminate Online PageBuilder Uploader
    
    Upload PageBuilder content to Luminate Online with automatic backups
    and secure credential management.
    """
    pass

@cli.command()
@click.argument('manifest_file', type=click.Path(exists=True))
@click.option('--config', '-c', default='config.json', 
              help='Configuration file (default: config.json)')
@click.option('--dry-run', is_flag=True, 
              help='Show what would be uploaded without actually uploading')
@click.option('--include', multiple=True, 
              help='Only upload PageBuilders matching these names (can be used multiple times)')
@click.option('--exclude', multiple=True, 
              help='Exclude PageBuilders matching these names (can be used multiple times)')
@click.option('--verbose', '-v', is_flag=True, 
              help='Verbose output')
def upload(manifest_file, config, dry_run, include, exclude, verbose):
    """
    Upload PageBuilders from a manifest file.
    
    MANIFEST_FILE: Path to the upload manifest JSON file created by the decomposer.
    """
    try:
        # Load manifest
        manifest = load_manifest(manifest_file)
        files = manifest.get('files', {})
        
        # Filter files based on include/exclude
        if include:
            files = {k: v for k, v in files.items() if any(pattern in k for pattern in include)}
        
        if exclude:
            files = {k: v for k, v in files.items() if not any(pattern in k for pattern in exclude)}
        
        if not files:
            click.echo(f"{Fore.YELLOW}⚠️  No files to upload after filtering{Style.RESET_ALL}")
            return
        
        print(f"{Fore.CYAN}🔍 Upload Plan{Style.RESET_ALL}")
        print(f"📁 Project: {Fore.YELLOW}{manifest.get('pagename', 'Unknown')}{Style.RESET_ALL}")
        print(f"📋 Files to upload: {len(files)}")
        
        if verbose:
            print(f"\n{Fore.CYAN}📄 File List:{Style.RESET_ALL}")
            for name, path in files.items():
                print(f"  • {name} → {path}")
        
        if dry_run:
            print(f"\n{Fore.YELLOW}🧪 DRY RUN MODE - No actual uploads will be performed{Style.RESET_ALL}")
            return
        
        # Confirm upload
        if not click.confirm(f"\n{Fore.YELLOW}Continue with upload?{Style.RESET_ALL}"):
            click.echo("Upload cancelled.")
            return
        
        # Perform upload
        with SecureLuminateUploader(config) as uploader:
            results = uploader.batch_upload(files)
        
        # Print summary
        print_summary(results, manifest)
        
    except LuminateUploadError as e:
        click.echo(f"{Fore.RED}❌ Upload error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}❌ Unexpected error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', default='config.json', 
              help='Configuration file (default: config.json)')
def test_auth(config):
    """Test authentication with Luminate Online."""
    try:
        print(f"{Fore.CYAN}🔐 Testing authentication...{Style.RESET_ALL}")
        
        with SecureLuminateUploader(config) as uploader:
            if uploader.authenticate():
                print(f"{Fore.GREEN}✅ Authentication successful!{Style.RESET_ALL}")
                print(f"{Fore.GREEN}🔗 Connected to: {uploader.config['luminate']['base_url']}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}❌ Authentication failed{Style.RESET_ALL}")
                sys.exit(1)
                
    except LuminateUploadError as e:
        click.echo(f"{Fore.RED}❌ Authentication error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)

@cli.command()
def setup():
    """Setup configuration file from template."""
    config_template = Path('config.json.template')
    config_file = Path('config.json')
    
    if config_file.exists():
        if not click.confirm(f"{Fore.YELLOW}config.json already exists. Overwrite?{Style.RESET_ALL}"):
            return
    
    if not config_template.exists():
        click.echo(f"{Fore.RED}❌ config.json.template not found{Style.RESET_ALL}", err=True)
        return
    
    # Copy template
    import shutil
    shutil.copy(config_template, config_file)
    
    print(f"{Fore.GREEN}✅ Created config.json from template{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠️  Please edit config.json and add your Luminate credentials{Style.RESET_ALL}")
    print(f"📝 Required fields:")
    print(f"  • luminate.username")
    print(f"  • luminate.password")
    print(f"  • luminate.base_url")

@cli.command()
@click.option('--config', '-c', default='config.json', 
              help='Configuration file (default: config.json)')
def validate_config(config):
    """Validate configuration file."""
    try:
        uploader = SecureLuminateUploader(config)
        print(f"{Fore.GREEN}✅ Configuration is valid{Style.RESET_ALL}")
        print(f"🔗 Base URL: {uploader.config['luminate']['base_url']}")
        print(f"👤 Username: {uploader.config['luminate']['username']}")
        print(f"🔒 Password: {'*' * len(uploader.config['luminate']['password'])}")
        
    except LuminateUploadError as e:
        click.echo(f"{Fore.RED}❌ Configuration error: {e}{Style.RESET_ALL}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    cli() 