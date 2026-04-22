export default function FuelCoinsBadge({ coins = 0 }) {
  return <div className="rounded-full bg-accent px-3 py-1 text-sm font-semibold text-white">FuelCoins: {coins}</div>
}
