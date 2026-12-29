import { useState } from 'react'
import { PaperCard } from './PaperCard'
import type { Answer } from './types'

// const example = {
//   arxiv_id: '1808.06934',
//   title: 'Title',
//   abstract: 'A short abstract',
//   score: 0.531,
// }


const messages: Record<string, string> = {
    'llm unavailable': "Couldn't write an answer right now. Here are the closest papers.",
    'no evidence': "These papers don't answer that question.",
    'bad citation': "The answer couldn't be verified, so it isn't shown.",
    'no citation': "The answer couldn't be verified, so it isn't shown.",
}

export default function App() {
    const [question, setQuestion] = useState('')
    const [result, setResult]  = useState<Answer | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    async function ask() { 
        setLoading(true)
        setError('')
        try {
            const response = await fetch(`/ask?q=${encodeURIComponent(question)}`)
            if(!response.ok) throw new Error(`status ${response.status}`)
            setResult(await response.json())
        } catch { 
            setResult(null)
            setError('Something went wrong. Try again')
        } finally { 
            setLoading(false)
        }
    }
    return (
        <main>
            <h1>Paper search</h1>
            <form onSubmit = {(e) => {e.preventDefault(); ask()}}>
                <input value={question} onChange={(e) => setQuestion(e.target.value)} />
                <button disabled={loading}>Ask</button>
            </form>
            {error && <p role = "alert">{error}</p>}
            {result?.reason && <p>{messages[result.reason]}</p>}
            {loading && <p>Cooking an answer...</p>}
            {result?.answer && <p>{result.answer}</p>} 
            {result?.papers.map((p) => <PaperCard key={p.arxiv_id} paper={p} />)}
        </main>
    )
}