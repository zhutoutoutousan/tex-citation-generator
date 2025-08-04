# TeX Citation Generator

**🚀 Automatically add citations to your TeX files while writing papers - NO CODING REQUIRED!**

Write your academic papers in Cursor with confidence, knowing that relevant citations will be automatically added to your TeX documents. This tool searches academic databases and intelligently adds BibTeX citations to your paragraphs.

## ✨ What It Does

- **🎯 Automatic Citation Detection**: Finds relevant academic papers for your paragraphs
- **📚 Multi-Database Search**: Searches arXiv, Crossref, and Semantic Scholar
- **📝 Smart BibTeX Generation**: Creates properly formatted bibliography entries
- **⚡ Seamless Integration**: Works with your existing TeX workflow in Cursor
- **🔄 Zero Configuration**: Just run and it works!

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Write Your Paper
Just write your TeX document normally in Cursor. No special formatting needed!

### 3. Generate Citations
```bash
python tex_citation_generator.py
```

That's it! Your paper will be automatically updated with relevant citations.

## 📖 How It Works

1. **Write Your Paper** → Write normally in Cursor, no special formatting
2. **Run the Script** → One command processes all your .tex files
3. **Automatic Citations** → Relevant papers are found and citations added
4. **Bibliography Generated** → Complete .bib file created automatically

## 🎯 Perfect for Academic Writing

### ✅ **No Coding Required**
- Just write your paper normally
- Run one command
- Citations appear automatically

### ✅ **Works with Cursor**
- Seamless integration with your writing workflow
- No need to switch between tools
- Automatic processing of your TeX files

### ✅ **Intelligent Paper Matching**
- Searches multiple academic databases
- Finds papers relevant to your content
- Generates proper BibTeX citations

## 📁 File Structure

```
your-paper.tex          # Your original paper
your-paper.bib          # Generated bibliography (auto-created)
citation_generator.log  # Processing log (auto-created)
```

## 🛠️ Usage Options

### Basic Usage
```bash
# Process all .tex files in current directory
python tex_citation_generator.py
```

### Advanced Options
```bash
# Process specific directory
python tex_citation_generator.py --directory /path/to/papers

# Limit citations per paragraph
python tex_citation_generator.py --max-papers 3

# Verbose logging
python tex_citation_generator.py --verbose
```

## 📊 Supported Academic Databases

- **arXiv** - Open access repository for physics, mathematics, computer science
- **Crossref** - Academic citation database with DOI links
- **Semantic Scholar** - AI-powered research tool

## 📝 Example Workflow

### Before Running Script
```latex
\documentclass{article}
\begin{document}

Machine learning has revolutionized many fields in recent years. Deep learning models have shown remarkable performance in image recognition tasks.

\end{document}
```

### After Running Script
```latex
\documentclass{article}
\begin{document}

Machine learning has revolutionized many fields in recent years. Deep learning models have shown remarkable performance in image recognition tasks. \cite{anderson_machine_learning_2020} \cite{smith_deep_learning_survey}

\end{document}
```

### Generated Bibliography
```bibtex
@article{anderson_machine_learning_2020,
  author = {Anderson, Mark},
  title = {Machine Learning and Quantum Computing: A Survey},
  year = {2020},
  journal = {IEEE Transactions on Machine Learning},
  doi = {10.1109/TML.2020.123456},
  url = {https://doi.org/10.1109/TML.2020.123456},
}
```

## 🔧 Features

- **🎯 Smart Paragraph Detection**: Automatically finds meaningful paragraphs
- **📚 Multi-Source Search**: Searches multiple academic databases
- **🔄 Duplicate Removal**: Eliminates duplicate papers
- **📝 Proper BibTeX**: Generates correctly formatted bibliography entries
- **⚡ Rate Limiting**: Respects API limits automatically
- **🛡️ Error Handling**: Graceful handling of network issues

## 📋 Requirements

- Python 3.7+
- Internet connection for database searches
- TeX files with `\begin{document}` and `\end{document}`

## 🚨 Important Notes

- **Backup Your Files**: Always backup your TeX files before running
- **Internet Required**: Needs internet connection to search databases
- **Rate Limits**: Includes delays to respect academic database limits
- **Review Citations**: Always review suggested citations for relevance

## 🔍 Troubleshooting

### Common Issues

1. **No .tex files found**: Ensure you're in the correct directory
2. **API errors**: Check your internet connection
3. **No citations found**: Try adjusting the `--max-papers` parameter

### Log Files

Check `citation_generator.log` for detailed processing information:
- Files processed
- Papers found
- Errors encountered
- Processing statistics

## 🤝 Contributing

Feel free to contribute by:
- Adding support for more academic databases
- Improving the paragraph extraction algorithm
- Enhancing the citation matching logic
- Adding more configuration options

## 📄 License

This project is open source. Feel free to use and modify as needed.

## ⚠️ Disclaimer

This tool is designed to assist with academic writing by finding relevant papers. Always review and verify the relevance of suggested citations before including them in your work.

---

**🎉 Happy writing! Focus on your content, let us handle the citations!** 