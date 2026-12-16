# AI YouTube Cartoon Automation

An n8n workflow designed to orchestrate Hindi 3D cartoon production through a local rendering backend.

## Workflow

```mermaid
flowchart TD
 A[Manual trigger] --> C[POST /render]
 B[Daily 10 AM IST] --> C
 C --> D[POST /upload with job ID]
```

The render endpoint is intended to generate a story, Hindi audio and video using Blender and FFmpeg. The upload endpoint is intended to upload privately when enabled. These backend capabilities have not been verified from the workflow alone.

## Setup
1. Install and start n8n.
2. Import `cartoon_workflow.json`.
3. Start the compatible local backend on port 8765 (backend source not included).
4. Configure the X-Cartoon-Key header in both HTTP nodes with your own key, preferably using n8n Header Auth credentials.
5. Test manually before enabling the schedule. The workflow is inactive by default.

## Security
Never commit real keys, OAuth tokens, credentials or private configuration. The exported key was replaced with a placeholder. Rotate the original key if exposed.

## Status
Workflow export available; backend source and end-to-end execution not verified. External services may incur costs.
