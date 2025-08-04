#!/usr/bin/env python3
"""
Test script for the TeX Citation Generator

This script demonstrates the basic functionality of the citation generator
by processing a sample TeX file.
"""

import os
import sys
from pathlib import Path

def test_citation_generator():
    """Test the citation generator with the sample file"""
    
    # Check if sample.tex exists
    sample_file = Path("sample.tex")
    if not sample_file.exists():
        print("Error: sample.tex not found. Please ensure the sample file exists.")
        return False
    
    print("Testing TeX Citation Generator...")
    print("=" * 50)
    
    # Import and test the basic version
    try:
        from tex_citation_generator import TeXProcessor
        
        print("Testing basic citation generator...")
        processor = TeXProcessor()
        
        # Test file discovery
        tex_files = processor.find_tex_files(".")
        print(f"Found {len(tex_files)} .tex files")
        
        # Test paragraph extraction
        if tex_files:
            paragraphs = processor.extract_paragraphs(tex_files[0])
            print(f"Extracted {len(paragraphs)} paragraphs from {tex_files[0]}")
            
            # Show first paragraph
            if paragraphs:
                print(f"First paragraph preview: {paragraphs[0][:100]}...")
        
        print("Basic tests completed successfully!")
        
    except ImportError as e:
        print(f"Error importing basic citation generator: {e}")
        return False
    except Exception as e:
        print(f"Error in basic tests: {e}")
        return False
    
    # Test enhanced version
    try:
        from tex_citation_generator_enhanced import EnhancedTeXProcessor
        
        print("\nTesting enhanced citation generator...")
        processor = EnhancedTeXProcessor()
        
        # Test file discovery
        tex_files = processor.find_tex_files(".")
        print(f"Found {len(tex_files)} .tex files")
        
        # Test paragraph extraction
        if tex_files:
            paragraphs = processor.extract_paragraphs(tex_files[0])
            print(f"Extracted {len(paragraphs)} paragraphs from {tex_files[0]}")
            
            # Show first paragraph
            if paragraphs:
                print(f"First paragraph preview: {paragraphs[0][:100]}...")
        
        print("Enhanced tests completed successfully!")
        
    except ImportError as e:
        print(f"Error importing enhanced citation generator: {e}")
        return False
    except Exception as e:
        print(f"Error in enhanced tests: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("All tests completed successfully!")
    print("\nTo run the citation generator on your .tex files:")
    print("python tex_citation_generator.py")
    print("or")
    print("python tex_citation_generator_enhanced.py")
    
    return True

def create_sample_tex():
    """Create a sample TeX file if it doesn't exist"""
    sample_content = r"""\documentclass{article}
\usepackage{cite}

\title{Sample Document for Citation Generator}
\author{Your Name}
\date{\today}

\begin{document}

\maketitle

\section{Introduction}

Machine learning has become a fundamental technology in modern computing. Deep learning models have demonstrated exceptional performance in various domains including computer vision, natural language processing, and speech recognition. These advances have been driven by the availability of large datasets and increased computational power.

\section{Deep Learning Applications}

Convolutional neural networks have revolutionized image classification tasks. They can automatically learn hierarchical features from raw pixel data, making them particularly effective for visual recognition problems. Recent developments in attention mechanisms have further improved the performance of these models.

\section{Natural Language Processing}

Transformer architectures have become the standard for many natural language processing tasks. The attention mechanism allows models to focus on relevant parts of the input sequence, leading to better performance in tasks like machine translation and text generation. BERT and GPT models have shown remarkable capabilities in understanding and generating human language.

\section{Conclusion}

The field of artificial intelligence continues to evolve rapidly. New architectures and training methods are constantly being developed, pushing the boundaries of what machines can learn and accomplish. Future research will likely focus on making these models more efficient, interpretable, and accessible to a wider range of applications.

\end{document}"""
    
    with open("sample.tex", "w", encoding="utf-8") as f:
        f.write(sample_content)
    
    print("Created sample.tex file")

if __name__ == "__main__":
    # Create sample file if it doesn't exist
    if not Path("sample.tex").exists():
        print("Creating sample.tex file...")
        create_sample_tex()
    
    # Run tests
    success = test_citation_generator()
    
    if success:
        print("\nTest completed successfully!")
        sys.exit(0)
    else:
        print("\nTest failed!")
        sys.exit(1) 