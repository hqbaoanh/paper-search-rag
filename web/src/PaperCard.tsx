import type { Paper } from './types'

export function PaperCard({ paper }: {paper : Paper}) {
    return (
        <article> 
            <h3>{paper.title}</h3>
            <p>{paper.arxiv_id}</p>
            <p>{paper.abstract}</p>
        </article>
    )
}