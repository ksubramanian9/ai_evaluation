---
layout: diagram-bullets
title: "RAG: measure each stage, then the whole"
diagram: rag-pipeline.svg
nodes: [rag-retrieval-evals, rag-generation-evals, rag-end-to-end-evals]
---
- Component scores don't explain the whole system; evaluate end to end as well
- ChatGPT fell from 96% to 76% accuracy as noise rose to 80% of retrieved documents
- Given counterfactual documents, it scored 9%, against 89% without them
- No straightforward RAG system in CRAG passed 20% truthfulness, so report hallucination separately

## Notes
Split the pipeline so you can tell a retrieval miss from a generation failure. Retrieval metrics ask whether the evidence came back; generation metrics ask whether the model used it faithfully, and whether it refuses when nothing relevant was found. The RGB numbers show how much the generator depends on clean context. CRAG scores a wrong answer below a missing one, so hallucination isn't hidden inside accuracy. When component and end-to-end results disagree, inject the gold context and see whether the generator gets it right.

## Sources
- [Yu et al. 2024, RAG eval survey](https://arxiv.org/abs/2405.07437)
- [Chen et al. 2023, RGB](https://arxiv.org/abs/2309.01431)
- [Yang et al. 2024, CRAG](https://arxiv.org/abs/2406.04744)
