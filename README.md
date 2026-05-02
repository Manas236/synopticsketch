# SynopticSketch

This command-line Python tool helps users quickly generate concise summaries of longer text documents. Instead of relying on complex AI or machine learning models, SynopticSketch employs a purely statistical, extractive approach. It meticulously analyzes the input text, identifying the most important sentences based on factors like word frequency (carefully excluding common stop words to focus on meaningful content) and strategic sentence positioning. The tool then reconstructs a summary by piecing together these highly-ranked sentences in their original order, ensuring coherence. Users gain control over the output length, able to specify the desired summary as a percentage of the original document or a fixed number of key sentences. This makes SynopticSketch incredibly useful for rapidly grasping the main points of lengthy articles, detailed reports, or dense research papers without needing to read every word, significantly aiding in efficient information triage, content review, and study.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Modules](#modules)
- [Future Work](#future-work)
- [License](#license)

## Installation

```bash
git clone <repo-url>
cd synopticsketch
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Run the main entry point to start SynopticSketch.

## Project Structure

```
├── cli.py
├── text_processor.py
├── summarizer.py
├── utils.py
├── web_fetcher.py
├── config_manager.py
├── file_input_handler.py
├── summary_formatter.py
├── requirements.txt
└── README.md
```

## Modules

- **cli**: Core module for cli functionality.
- **processing**: Core module for processing functionality.
- **core**: Core module for core functionality.
- **utils**: Core module for utils functionality.

## Future Work

- [ ] Add comprehensive test suite
- [ ] Implement CI/CD pipeline
- [ ] Add Docker support
- [ ] Improve error handling and edge cases
- [ ] Add configuration documentation
- [ ] Performance optimization

## License

This project is licensed under the MIT License.
