export default function QueueBadge({ level }) {
  const label = level >= 4 ? 'Heavy queue' : level >= 2 ? 'Moderate queue' : 'Low queue'
  return <span className="inline-flex rounded-full bg-amber-100 px-2 py-1 text-xs text-amber-800">{label}</span>
}
