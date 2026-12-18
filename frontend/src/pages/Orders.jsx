import Bookings from '../components/Bookings'
import { useState, useEffect } from 'react'
import { api, date, money } from '../api'
export default function Orders({ manage, user }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  useEffect(() => {
    api(manage ? 'manage/' : 'orders/')
      .then(setData)
      .catch((e) => setError(e.message))
  }, [manage])
  async function update(id, status) {
    setSaving(true)
    setError('')
    try {
      setData(await api('manage/', { id, status }))
    } catch (e) {
      setError(e.message)
    } finally {
      setSaving(false)
    }
  }
  async function logout() {
    try {
      await api('logout/', {})
      location.assign('/')
    } catch (e) {
      setError(e.message)
    }
  }
  return (
    <section className="sheet">
      <div className="row">
        <small>{user.username}</small>
        <button onClick={logout}>Выйти</button>
      </div>
      <h1>{manage ? 'Кабинет администратора' : 'Мои заказы'}</h1>
      {user.staff && (
        <p>
          <a href={manage ? '/admin/siteapp/product/' : '/manage/'}>
            {manage ? 'Управление товарами' : 'Все заказы магазина'}
          </a>
        </p>
      )}
      {manage && user.staff && (
        <p>
          <a href="/admin/tourism/">
            КомфортОтдых · Туры, клиенты и бронирования
          </a>
        </p>
      )}
      {error && <p role="alert">{error}</p>}
      {!data && !error && <p>Загружаем заказы…</p>}
      {data?.orders.length === 0 && (
        <p>
          {manage ? (
            'В магазине пока нет заказов.'
          ) : (
            <>
              Вы ещё не оформляли заказы.{' '}
              <a href="/#catalog">Открыть каталог</a>
            </>
          )}
        </p>
      )}
      {data?.orders.map((o) => (
        <section className="order" key={o.id}>
          <div className="row">
            <b>
              №{o.id} · {date(o.created)}{' '}
              {manage && ' · ' + o.customer__username}
            </b>
            {manage ? (
              <select
                disabled={saving}
                aria-label={'Статус заказа ' + o.id}
                value={o.status}
                onChange={(e) => update(o.id, e.target.value)}
              >
                {Object.entries(data.labels).map(([v, label]) => (
                  <option key={v} value={v}>
                    {label}
                  </option>
                ))}
              </select>
            ) : (
              <strong>{data.labels[o.status]}</strong>
            )}
          </div>
          {o.items.map((item, i) => (
            <p key={i}>
              {item.name} · {item.qty} × {money(item.price)}
            </p>
          ))}
          <b>Итого {money(o.total)}</b>
        </section>
      ))}
      {!manage && <Bookings />}
    </section>
  )
}
