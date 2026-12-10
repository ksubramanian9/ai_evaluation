---
layout: bullets
title: "Building a retrieval test set"
nodes: [rag-retrieval-evals, synthetic-data-generation]
chapter: 7
status: draft
---
- Sample chunks from your corpus and have an LLM write questions each one answers
- Drop questions that are too easy or answerable without the chunk
- Check recall@k first: if the right chunk never arrives, nothing downstream can fix it
- Tune chunking, embeddings and k against this set, not by eye

## Notes
Generating questions from known chunks gives you relevance labels for free. The risk is questions that copy the chunk's wording, which makes retrieval look easier than it is with real users.

Reading prompt: ch. 7, how the book builds retrieval test sets and checks their quality.

## Sources
- practitioner: [Husain & Shankar, AI evals FAQ](https://hamel.dev/blog/posts/evals-faq/)
