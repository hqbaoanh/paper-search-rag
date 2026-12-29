export type Paper = { 
    arxiv_id: string 
    title: string 
    abstract: string 
    score: number
}

export type Answer = { 
    query: string 
    answer: string | null
    reason: string | null 
    papers: Paper[]
}