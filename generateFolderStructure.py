#!/usr/bin/env python3

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

# File type icons mapping
FILE_TYPE_ICONS = {
    '.js': '💻',
    '.ts': '💻',
    '.py': '💻',
    '.java': '💻',
    '.md': '📜',
    '.txt': '📜',
    '.json': '📊',
    '.jpg': '🖼️',
    '.png': '🖼️',
    '.gif': '🖼️',
    '.mp4': '🎥',
    '.avi': '🎥',
    '.mp3': '🎵',
    '.wav': '🎵',
    '.pdf': '📚',
    '.docx': '📚',
}

# ANSI color codes for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    CYAN = '\033[96m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'

def get_file_icon(file_name):
    """Get icon for file based on extension"""
    ext = os.path.splitext(file_name)[1].lower()
    return FILE_TYPE_ICONS.get(ext, '📄')

def format_size(size_bytes):
    """Format file size from bytes to KB"""
    return f"{(size_bytes / 1024):.1f}"

def generate_tree(directory, prefix="", colorize=False, max_depth=float('inf'), 
                  current_depth=0, ignore_patterns=None):
    """
    Generate directory tree structure
    
    Returns:
        tuple: (tree_string, file_count, folder_count, file_types_dict)
    """
    if ignore_patterns is None:
        ignore_patterns = []
    
    # Default ignore patterns
    default_ignores = ['node_modules', '.git', '.expo', '.next', '.DS_Store', '.ini']
    ignore_patterns = default_ignores + ignore_patterns
    
    if current_depth > max_depth:
        return '', 0, 0, {}
    
    try:
        # Get all entries in directory
        entries = []
        with os.scandir(directory) as it:
            for entry in it:
                if entry.name not in ignore_patterns:
                    entries.append(entry)
        
        # Sort: directories first, then files
        entries.sort(key=lambda e: (not e.is_dir(), e.name.lower()))
        
        tree = ''
        file_count = 0
        folder_count = 0
        file_types = {}
        
        for index, entry in enumerate(entries):
            is_last = index == len(entries) - 1
            connector = '└─' if is_last else '├─'
            full_path = entry.path
            
            # Get icon and format display name
            if entry.is_dir():
                icon = '📁'
                display_name = entry.name
                if colorize:
                    display_name = f"{Colors.BLUE}{Colors.BOLD}{display_name}{Colors.END}"
                folder_count += 1
            else:
                icon = get_file_icon(entry.name)
                display_name = entry.name
                
                # Get file size
                try:
                    stats = entry.stat()
                    size = format_size(stats.st_size)
                    display_name += f" ({size} KB)"
                except OSError:
                    display_name += " (?)"
                
                if colorize:
                    display_name = f"{Colors.GREEN}{display_name}{Colors.END}"
                
                file_count += 1
                
                # Count file types
                ext = os.path.splitext(entry.name)[1].lower()
                if not ext:
                    ext = 'other'
                file_types[ext] = file_types.get(ext, 0) + 1
            
            # Add line to tree
            colored_icon = icon
            if colorize:
                if entry.is_dir():
                    colored_icon = f"{Colors.BLUE}{icon}{Colors.END}"
                else:
                    colored_icon = f"{Colors.GREEN}{icon}{Colors.END}"
            
            tree += f"{prefix}{connector} {colored_icon} {display_name}\n"
            
            # Recursively process subdirectories
            if entry.is_dir():
                next_prefix = prefix + ('   ' if is_last else '│  ')
                sub_tree, sub_files, sub_folders, sub_types = generate_tree(
                    full_path, next_prefix, colorize, max_depth, 
                    current_depth + 1, ignore_patterns
                )
                tree += sub_tree
                file_count += sub_files
                folder_count += sub_folders
                
                # Merge file types
                for ext, count in sub_types.items():
                    file_types[ext] = file_types.get(ext, 0) + count
        
        return tree, file_count, folder_count, file_types
    
    except PermissionError:
        # Skip directories we can't access
        return '', 0, 0, {}

def main():
    parser = argparse.ArgumentParser(description='Generate folder structure tree')
    parser.add_argument('--ignore', type=str, default='', 
                       help='Comma-separated list of patterns to ignore')
    parser.add_argument('--depth', type=int, default=float('inf'),
                       help='Maximum depth to traverse')
    parser.add_argument('--color', action='store_true',
                       help='Enable colored output in terminal')
    
    args = parser.parse_args()
    
    # Parse ignore patterns
    ignore_patterns = [p.strip() for p in args.ignore.split(',')] if args.ignore else []
    max_depth = args.depth if args.depth != float('inf') else float('inf')
    
    # Get current directory
    current_dir = os.getcwd()
    root_name = os.path.basename(current_dir)
    output_file = 'folder-structure.md'
    
    try:
        # Generate tree structure
        tree, file_count, folder_count, file_types = generate_tree(
            current_dir, '', False, max_depth, 0, ignore_patterns
        )
        
        # Generate file types summary
        file_types_summary = '\n'.join([
            f"- **{ext if ext != 'other' else 'other'}**: {count}"
            for ext, count in sorted(file_types.items())
        ])
        
        # Create markdown content
        markdown_content = f"""# Folder Structure

## Summary
- **Total Folders**: {folder_count}
- **Total Files**: {file_count}
- **Root Directory**: {root_name}

### File Types
{file_types_summary}

## Table of Contents
- [Directory Structure](#directory-structure)

## Directory Structure

{root_name}/
{tree}

"""
        
        # Write to file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        # Print success message
        print(f"{Colors.CYAN}✔ Folder structure saved to {output_file}{Colors.END}")
        print(f"{Colors.CYAN}Summary: {folder_count} folders, {file_count} files{Colors.END}")
        
        # Print colored tree to terminal
        colored_tree, _, _, _ = generate_tree(
            current_dir, '', args.color, max_depth, 0, ignore_patterns
        )
        print(f"{root_name}/")
        print(colored_tree)
    
    except Exception as e:
        print(f"{Colors.RED}Error: {str(e)}{Colors.END}")
        sys.exit(1)

if __name__ == "__main__":
    main()