import { useEffect, useState } from 'react'
import { api, date, money } from '../api'
import Gear from '../components/Gear'
import '../styles/tours.css'

function Reservation({ tour }) {
  const [seats, setSeats] = useState(1)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(e) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const contact = Object.fromEntries(form)
    contact.phone = contact.phone.replace(/[ ()-]/g, '')
    if (!/^\+?[0-9]{7,15}$/.test(contact.phone))
      return setError('Проверьте телефон. Нужно от 7 до 15 цифр.')
    setBusy(true)
    try {
      await api(
        'tourism/bookings/',
        { tour: tour.id, price: tour.price, seats: Number(seats), contact },
        { json: true },
      )
      location.assign('/profile/#bookings')
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }
  return (
    <form className="reservation" onSubmit={submit}>
      <label>
        Участники
        <input
          type="number"
          min="1"
          max={tour.available}
          required
          value={seats}
          onChange={(e) => setSeats(e.target.value)}
        />
      </label>
      <label>
        Имя и фамилия
        <input
          name="name"
          autoComplete="name"
          required
          maxLength={150}
          pattern=".*\S.*"
        />
      </label>
      <label>
        Телефон
        <input
          type="tel"
          name="phone"
          autoComplete="tel"
          required
          maxLength={24}
        />
      </label>
      <label>
        Почта
        <input
          type="email"
          name="email"
          autoComplete="email"
          required
          maxLength={254}
        />
      </label>
      <p>
        Учебная бронь без оплаты. Мы сохраним эти данные в карточке клиента.
      </p>
      {error && <p role="alert">{error}</p>}
      <button disabled={busy} className="cta">
        Забронировать за {money(tour.price * seats)}
      </button>
    </form>
  )
}

export default function Tours({ products, user, change, cart }) {
  const [countries, setCountries] = useState([])
  const [tours, setTours] = useState(null)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(location.hash.slice(1))
  useEffect(() => {
    api('tourism/countries/')
      .then(setCountries)
      .catch((e) => setError(e.message))
  }, [])
  useEffect(() => {
    let current = true
    api('tourism/tours/?public=1&' + query)
      .then((rows) => {
        if (current) setTours(rows)
      })
      .catch((e) => {
        if (current) setError(e.message)
      })
    return () => {
      current = false
    }
  }, [query])
  useEffect(() => {
    if (tours && location.hash)
      document.getElementById(location.hash.slice(1))?.scrollIntoView()
  }, [tours])
  function filter(e) {
    e.preventDefault()
    const fields = new URLSearchParams(new FormData(e.currentTarget))
    for (const key of [...fields.keys()])
      if (!fields.get(key)) fields.delete(key)
    if (
      fields.has('after') &&
      fields.has('before') &&
      fields.get('after') > fields.get('before')
    )
      return setError('Дата возвращения раньше выезда. Проверьте даты.')
    setError('')
    setQuery(fields.toString())
  }
  return (
    <>
      <section className="travel">
        <small>КомфортОтдых</small>
        <h1>Туры и походы</h1>
      </section>
      <form
        className="tourFilters"
        onSubmit={filter}
        onReset={() => {
          setQuery('')
          setError('')
        }}
      >
        <label>
          Страна
          <select name="country">
            <option value="">Все страны</option>
            {countries.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Цена до, ₽
          <input
            type="number"
            name="max_price"
            min="1"
            max="2147483647"
            placeholder="На человека"
          />
        </label>
        <label>
          Выезд не раньше
          <input type="date" name="after" />
        </label>
        <label>
          Возвращение не позже
          <input type="date" name="before" />
        </label>
        <button className="cta">Найти тур</button>
        <button type="reset">Сбросить</button>
      </form>
      {error && <p role="alert">{error}</p>}
      {!error && !tours && <p>Загружаем маршруты…</p>}
      {tours?.length === 0 && (
        <p>Нет подходящих маршрутов. Попробуйте другие даты или цену.</p>
      )}
      <div className="routes">
        {tours?.map((t) => {
          const id = 'tour-' + t.id
          const gear = products.filter((p) => t.gear.includes(p.id))
          const details = gear.length ? 'Снаряжение и бронь' : 'Бронирование'
          return (
            <article className="route" id={id} key={id}>
              <small>
                {t.country_name} · {date(t.start)} — {date(t.end)}
              </small>
              <h2>{t.title}</h2>
              <p>{t.description}</p>
              <div className="row">
                <strong>{money(t.price)} / чел.</strong>
                <span>
                  Свободные места · {t.available} из {t.capacity}
                </span>
              </div>
              <button
                className="expand"
                aria-expanded={open === id}
                onClick={() => setOpen(open === id ? '' : id)}
              >
                {open === id ? 'Свернуть' : details}{' '}
                <span>{open === id ? '−' : '+'}</span>
              </button>
              {open === id && (
                <div>
                  {gear.map((p) => (
                    <div key={p.id} className="suggestion">
                      <Gear product={p} />
                      <span>
                        {p.name}
                        <br />
                        {money(p.price)}
                      </span>
                      {cart[p.id] ? (
                        <a href="/cart/">В корзине</a>
                      ) : (
                        <button onClick={() => change(p.id, 1)}>
                          Добавить
                        </button>
                      )}
                    </div>
                  ))}
                  {!t.available ? (
                    <p>Мест нет</p>
                  ) : user.username ? (
                    <Reservation tour={t} />
                  ) : (
                    <a
                      className="cta"
                      href={
                        '/login/?next=' + encodeURIComponent('/tours/#' + id)
                      }
                    >
                      Войти для бронирования
                    </a>
                  )}
                </div>
              )}
            </article>
          )
        })}
      </div>
    </>
  )
}
