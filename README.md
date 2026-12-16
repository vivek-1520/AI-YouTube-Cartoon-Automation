# AI-Powered YouTube Cartoon Automation

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-EA4B71?style=for-the-badge&logo=n8n&logoColor=white)
![Blender](https://img.shields.io/badge/Blender-F5792A?style=for-the-badge&logo=blender&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)
![YouTube](https://img.shields.io/badge/YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)

## Project Overview

A locally hosted, AI-powered content automation system designed to automate Hindi 3D cartoon video production and optional YouTube publishing.

The project combines workflow automation, generative AI, Python backend development, 3D animation, text-to-speech, and video processing into a unified content production pipeline.

## Key Features

- Automated Hindi story selection
- Optional AI story generation using Ollama and Qwen
- Offline Hindi text-to-speech generation
- Procedural 3D character animation using Blender
- Automated video processing using FFmpeg
- Vertical 1080 x 1920 video format
- Scheduled execution using n8n
- Manual execution for testing
- Optional private YouTube video upload
- Google OAuth 2.0 integration
- Duplicate upload prevention
  
 ## n8n Workflow Preview

![n8n Automation Workflow](workflow.png)



## System Architecture

```mermaid
flowchart TD
    A[Manual Trigger] --> C[n8n Workflow]
    B[Daily Schedule - 10 AM IST] --> C
    C --> D[Python REST API]
    D --> E[Hindi Story Generation]
    E --> F[Hindi Voice Generation]
    F --> G[Blender 3D Animation]
    G --> H[FFmpeg Video Processing]
    H --> I[Final Cartoon Video]
    I --> J[Optional YouTube Upload]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and automation logic |
| n8n | Workflow orchestration |
| Ollama and Qwen | Optional AI story generation |
| Blender | 3D animation and rendering |
| eSpeak NG | Offline Hindi narration |
| FFmpeg | Audio and video processing |
| REST API | Backend communication |
| YouTube Data API | Video publishing |
| OAuth 2.0 | YouTube authentication |

## Project Structure

```text
AI-YouTube-Cartoon-Automation/
├── factory.py
├── render.py
├── cartoon_workflow.json
├── episodes.json
├── config.example.json
├── requirements.txt
├── SETUP.md
├── README.md
└── .gitignore
```

## Getting Started

### Prerequisites

- Python
- Node.js
- n8n
- Blender
- FFmpeg
- eSpeak NG
- Ollama (optional)
- Google Cloud credentials (optional)

### Installation

Clone the repository:

```bash
git clone https://github.com/vivek-1520/AI-YouTube-Cartoon-Automation.git
cd AI-YouTube-Cartoon-Automation
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

### Configuration

1. Create config.json using config.example.json.
2. Configure the required local executable paths.
3. Configure a private backend authentication key.
4. Start the Python backend on port 8765.
5. Start n8n and import cartoon_workflow.json.
6. Configure the X-Cartoon-Key header in both HTTP nodes.
7. Configure Google OAuth credentials if YouTube uploading is required.
8. Test the workflow manually before enabling scheduled execution.

For detailed commands and configuration instructions, see [SETUP.md](SETUP.md).

## Security

- Private credentials must be stored locally.
- API keys and OAuth tokens must never be committed.
- Backend requests use an authentication header.
- YouTube publishing is optional.
- Sensitive configuration files should be excluded from version control.

## Use Cases

- Automated YouTube content production
- Hindi educational and entertainment videos
- AI-assisted storytelling
- Automated 3D animation pipelines
- Content creation workflow automation

## Project Status

The workflow, Python backend, rendering engine and starter story library are included in this repository.

End-to-end rendering and YouTube publishing verification are pending. The default story mode uses predefined episodes, with optional AI-generated stories.

## Future Improvements

- Advanced AI-generated storylines
- More realistic Hindi voices
- Additional 3D characters and environments
- Automated thumbnail generation
- AI-powered title and description generation
- Multi-language support
- Web-based monitoring dashboard
- Cloud deployment

## Skills Demonstrated

- Python Backend Development
- Generative AI Integration
- Workflow Automation
- REST API Integration
- Multimedia Processing
- OAuth Authentication
- System Architecture
- 3D Animation Automation

## Author

**Vivek Kumar**

B.Tech Computer Science and Engineering

GitHub: [vivek-1520](https://github.com/vivek-1520)

---

If you find this project interesting, consider giving the repository a star.
