import type { Paper } from './types'

export function PaperCard({ paper }: { paper: Paper }) {
  return (
    <article id={paper.arxiv_id}>
      <h3><a href={`https://arxiv.org/abs/${paper.arxiv_id}`}>{paper.title}</a></h3>
      <p>{paper.arxiv_id}</p>
      <details>
        <summary>Abstract</summary>
        <p>{paper.abstract}</p>
      </details>
    </article>
  )
}