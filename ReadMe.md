This is a comprehensive README.md file tailored for your Beast-AI project. It covers installation, configuration, RAG features, and usage instructions.

🐺 BEAST-AI

BEAST-AI is a high-performance, terminal-based AI chat agent featuring a cinematic "Dark/Grim" ASCII interface. It utilizes Retrieval-Augmented Generation (RAG) to allow the AI to "learn" from your local documents and web links in real-time. Powered by OpenRouter, it defaults to the Dolphin-Mistral-24B model for uncensored, intelligent interactions.

⚡ Features

Cinematic Terminal UI: Custom RGB-mapped ASCII art with a "Darkness Level" configuration for a grim, professional aesthetic.

RAG (Retrieval-Augmented Generation):

Local Documents: Inject .txt, .md, .py, .js, and more into the AI's memory.

Web Scraping: Feed the AI a URL, and it will scrape the content for context.

Smart Search: Uses TF-IDF Vectorization and Cosine Similarity to find the most relevant information for your prompt.

Streaming Responses: Real-time, multi-colored streaming text for a dynamic chat experience.

Highly Configurable: Control chunk sizes, overlap, model selection, and visual darkness via environment files.

🛠️ Installation
1. Clone the Repository
code
Bash
download
content_copy
expand_less
git clone https://github.com/yourusername/beast-ai.git
cd beast-ai
2. Install Dependencies

It is recommended to use a virtual environment:

code
Bash
download
content_copy
expand_less
pip install -r requirements.txt

Note: If scikit-learn is not installed, the system will fallback to a basic keyword search for RAG.

3. Set Up Environment Variables

Create a .env file in the root directory and add your OpenRouter API key:

code
Env
download
content_copy
expand_less
OPENROUTER_API_KEY=your_api_key_here

Review the configuration files in the config/ folder:

api_config.env: OpenRouter endpoint settings.

ai_model.env: Change the model (default: Dolphin-Mistral-24B).

rag_config.env: Adjust chunking and storage paths.

🚀 Usage

Run the main script:

code
Bash
download
content_copy
expand_less
python Beast-AI.py
Main Menu

Chat (Normal): Standard AI conversation without external context.

Chat (RAG): The AI will search your rag_storage to answer questions based on your files/links.

Exit: Close the system.

In-Chat Commands

While in a chat session, you can use these commands to manage the AI's knowledge base:

/addfile <path_to_file>: Reads a local file, chunks it, and adds it to the RAG database.

/addlink <url>: Scrapes a website and adds its content to the database.

/ragstatus: Lists all documents and links currently indexed in the system.

quit or exit: Return to the main menu.

📂 Project Structure
code
Text
download
content_copy
expand_less
.
├── Beast-AI.py            # Main application logic
├── requirements.txt       # Python dependencies
├── .env                   # Private API keys (User created)
├── config/
│   ├── ai_model.env       # Model selection and token limits
│   ├── api_config.env     # API Endpoints
│   └── rag_config.env     # RAG chunking & storage settings
└── rag_storage/           # Created automatically
    ├── documents/         # Processed text files
    ├── links/             # Scraped web content
    └── chunks/            # Tokenized segments for searching
⚙️ Configuration Details
Variable	Description	Default
DARKNESS_LEVEL	Adjusts UI brightness (0.0 = Vibrant, 0.8 = Dark)	0.2
CHUNK_SIZE	Max characters per RAG knowledge chunk	1000
CHUNK_OVERLAP	Character overlap between chunks for context	200
AI_MODEL	The specific model ID from OpenRouter	dolphin-mistral-24b
⚠️ Requirements

Python 3.8+

OpenRouter API Key: Get one at openrouter.ai

Dependencies: requests, beautifulsoup4, colorama, python-dotenv, scikit-learn

🤝 Contributing

Fork the project.

Create your Feature Branch (git checkout -b feature/AmazingFeature).

Commit your changes (git commit -m 'Add some AmazingFeature').

Push to the Branch (git push origin feature/AmazingFeature).

Open a Pull Request.

📜 License

Distributed under the MIT License. See LICENSE for more information.

Disclaimer: BEAST-AI uses the Dolphin model which is designed to be uncensored. Please use responsibly.
