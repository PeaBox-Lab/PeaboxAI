# Known Issues v7.14.0
- Token projection remains character-estimated unless a future exact tokenizer adapter is configured.
- Automatic memory only uses an existing persisted Conversation Memory summary; it does not silently make an extra model call.
- Request preview is intentionally metadata-oriented and does not duplicate full sensitive context on screen.
