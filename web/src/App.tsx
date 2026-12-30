import { useState } from 'react'
import { PaperCard } from './PaperCard'
import type { Answer } from './types'
import { AnswerText } from './AnswerText'


const messages: Record<string, string> = {
    'llm unavailable': "Couldn't write an answer right now. Here are the closest papers.",
    'no evidence': "These papers don't answer that question.",
    'bad citation': "The answer couldn't be verified, so it isn't shown.",
    'no citation': "The answer couldn't be verified, so it isn't shown.",
}
const examples = [
    'How do neural networks learn?',
    'How does attention work in transformers?',
    'Can small changes to an image fool a neural network?',
    'How can robots learn from trial and error?',
    'How do recommendation systems work?',
    'Why do deep networks overfit?',
]

export default function App() {
    const [question, setQuestion] = useState('')
    const [result, setResult] = useState<Answer | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const home = !result && !loading && !error

    async function ask(q: string) {
        setQuestion(q)
        setResult(null)
        setLoading(true)
        setError('')
        try {
            const response = await fetch(`/ask?q=${encodeURIComponent(q)}`)
            if (!response.ok) throw new Error(`status ${response.status}`)
            setResult(await response.json())
        } catch {
            setError('Something went wrong. Try again')
        } finally {
            setLoading(false)
        }
    }

    function goHome() {
        setQuestion('')
        setResult(null)
        setError('')
    }

    return (
        <main className={home ? 'home' : 'results'}>
            <button className="logo" onClick={goHome} disabled={loading}>Paper search</button>
            <div>
                <h1>Ask a question, see the papers behind the answer</h1>
                {home && <p className="intro">Search thousands of arXiv papers in plain English.</p>}
                <form onSubmit={(e) => { e.preventDefault(); if (question.trim()) ask(question) }}>
                    <input
                        aria-label="Your question"
                        placeholder="What do you want to know?"
                        value={question}
                        onChange={(e) => setQuestion(e.target.value)}
                    />
                    <button disabled={loading}>Ask</button>
                </form>
                <p className="note">AI writes the answers, so check the papers. Questions are saved to improve the search.</p>
            </div>
            {!home && !loading && <button className="back" onClick={goHome}>Back to questions</button>}
            {home && (
                <div className="tiles">
                    {examples.map((q) => <button key={q} onClick={() => ask(q)}>{q}</button>)}
                </div>
            )}
            {error && <p role="alert">{error}</p>}
            {loading && <p role="status">Reading the papers...</p>}
            {result?.reason && <p>{messages[result.reason]}</p>}
            {result?.answer && <AnswerText text={result.answer} />}
            {result && (
                <div className="papers">
                    {result.papers.map((p) => <PaperCard key={p.arxiv_id} paper={p} />)}
                </div>
            )}
        </main>
    )
}