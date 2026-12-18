import { useEffect, useState } from 'react'
import { api, date, money } from '../api'

export default function Bookings() {
  const [rows, setRows] = useState([])
  const [error, setError] = useState('')
  useEffect(() => {
    api('tourism/bookings/')
      .then((data) => {
        setRows(data)
        if (location.hash === '#bookings')
          document.getElementById('bookings').scrollIntoView()
      })
      .catch((e) => setError(e.message))
  }, [])
  async function cancel(id) {
    if (
      !window.confirm(
        'Отменить бронь №' + id + '? Места снова станут доступны.',
      )
    )
      return
    try {
      const updated = await api('tourism/bookings/' + id + '/cancel/', {})
      setRows((items) => items.map((row) => (row.id === id ? updated : row)))
      setError('')
    } catch (e) {
      setError(e.message)
    }
  }
  return (
    <section id="bookings">
      <h2>Мои туры</h2>
      <p>
        <a href="/tours/">Выбрать маршрут</a>
      </p>
      {error && <p role="alert">{error}</p>}
      {rows.map((b) => (
        <div className="order" key={b.id}>
          <div className="row">
            <b>
              №{b.id} · {b.title}
            </b>
            <strong>{b.cancelled ? 'Отменено' : 'Забронировано'}</strong>
          </div>
          <p>
            Выезд {date(b.start)} · Участников: {b.seats} · {money(b.total)}
          </p>
          {b.can_cancel && (
            <button onClick={() => cancel(b.id)}>Отменить бронь</button>
          )}
        </div>
      ))}
    </section>
  )
}
