export function AnswerText({ text }: { text: string }) {
    const parts = text.split(/\[([^\]]+)\]/)
    return (
      <p className="answer">
        {parts.map((part, i) =>
          i % 2 === 0
            ? part
            : part.split(',').map((id) => (
                <a key={`${i}-${id}`} href={`#${id.trim()}`}>
                  [{id.trim()}]
                </a>
              )),
        )}
      </p>
    )
  }