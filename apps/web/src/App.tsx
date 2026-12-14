import { useEffect, useState } from 'react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from 'recharts'

interface Measurement {
  id: number
  recorded_at: string
  vibration_mm_s: number
  temperature_c: number
  current_a: number
}

const metrics = [
  {
    key: 'vibration_mm_s',
    title: 'Vibration',
    unit: 'mm/s',
    color: '#2563eb',
  },
  {
    key: 'temperature_c',
    title: 'Température',
    unit: '°C',
    color: '#ea580c',
  },
  {
    key: 'current_a',
    title: 'Courant moteur',
    unit: 'A',
    color: '#16a34a',
  },
] as const

function formatTime(timestamp: string) {
  return new Date(timestamp).toLocaleTimeString('fr-FR')
}

export default function App() {
  const [measurements, setMeasurements] = useState<Measurement[]>([])
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    let active = true
    let timer: number

    async function refresh() {
      try {
        const response = await fetch('/api/measurements', {
          signal: AbortSignal.timeout(3000),
        })

        if (!response.ok) {
          throw new Error('API indisponible')
        }

        const data: Measurement[] = await response.json()

        if (!active) return

        setMeasurements(previous => {
          const merged = new Map(
            previous.map(row => [row.id, row])
          )

          data.forEach(row => merged.set(row.id, row))

          return [...merged.values()]
            .sort((a, b) => a.id - b.id)
            .slice(-300)
        })

        setConnected(true)

      } catch {
        if (active) setConnected(false)
      } finally {
        if (active) {
          timer = window.setTimeout(refresh, 500)
        }
      }
    }

    refresh()

    return () => {
      active = false
      window.clearTimeout(timer)
    }
  }, [])

  const latest = measurements[measurements.length - 1]

  return (
    <main className="min-h-screen bg-slate-100 p-6 text-slate-900">
      <header className="mb-6 flex items-center justify-between">
        <h1 className="text-3xl font-bold">StorkMind</h1>

        <span
          className={`rounded-full px-3 py-1 text-sm ${
            connected
              ? 'bg-green-100 text-green-700'
              : 'bg-red-100 text-red-700'
          }`}
        >
          {connected ? 'API connectée' : 'API indisponible'}
        </span>
      </header>

      <div className="grid gap-4">
        {metrics.map(metric => (
          <section
            key={metric.key}
            className="rounded-xl border border-slate-200 bg-white p-4"
          >
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold">
                {metric.title}
              </h2>

              <span
                className="text-2xl font-bold tabular-nums"
                style={{ color: metric.color }}
              >
                {latest
                  ? latest[metric.key].toFixed(2)
                  : '—'}{' '}
                {metric.unit}
              </span>
            </div>

            <ResponsiveContainer width="100%" height={180}>
              <LineChart data={measurements}>
                <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" />

                <XAxis
                  dataKey="recorded_at"
                  tickFormatter={formatTime}
                  minTickGap={40}
                />

                <YAxis domain={['auto', 'auto']} />

                <Tooltip labelFormatter={value => formatTime(String(value))} />

                <Line
                  type="linear"
                  dataKey={metric.key}
                  name={metric.title}
                  unit={` ${metric.unit}`}
                  stroke={metric.color}
                  strokeWidth={2}
                  dot={false}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </section>
        ))}
      </div>
    </main>
  )
}
