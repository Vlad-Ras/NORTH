import { useState } from 'react'
import { Trash2, Minus, Plus } from 'lucide-react'
import Gear from '../components/Gear'
import { api, money } from '../api'

export default function Cart({ cart, products, change, user }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const items = products.filter((p) => cart[p.id])
  const total = items.reduce((sum, p) => sum + cart[p.id] * p.price, 0)
  const missing = Object.keys(cart).filter(
    (id) => !items.some((p) => String(p.id) === id),
  )
  async function checkout() {
    setBusy(true)
    try {
      const order = await api('orders/', { cart: JSON.stringify(cart), total })
      try {
        localStorage.removeItem('north-cart')
      } catch {
        setError(
          'Заказ №' +
            order.id +
            ' оформлен. Корзину очистить не удалось. Не отправляйте заказ повторно.',
        )
        return
      }
      location.assign('/profile/')
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }
  return (
    <section className="sheet">
      <h1>Корзина</h1>
      {missing.map((id) => (
        <p key={id}>
          Товар №{id} снят с продажи.{' '}
          <button
            aria-label={'Убрать недоступный товар №' + id}
            onClick={() => change(id, 0)}
          >
            Убрать
          </button>
        </p>
      ))}
      {!items.length && !missing.length && <p>Корзина пуста.</p>}
      {items.map((p) => (
        <div className="item" key={p.id}>
          <Gear product={p} />
          <b>{p.name}</b>
          <div className="qty">
            <button
              disabled={busy || cart[p.id] <= 1}
              onClick={() => change(p.id, cart[p.id] - 1)}
              aria-label={'Уменьшить: ' + p.name}
            >
              <Minus />
            </button>
            {cart[p.id]}
            <button
              disabled={busy || cart[p.id] >= 20}
              onClick={() => change(p.id, cart[p.id] + 1)}
              aria-label={'Увеличить: ' + p.name}
            >
              <Plus />
            </button>
          </div>
          <strong>{money(p.price * cart[p.id])}</strong>
          <button
            aria-label={'Удалить: ' + p.name}
            disabled={busy}
            onClick={() => change(p.id, 0)}
          >
            <Trash2 />
          </button>
        </div>
      ))}
      {items.length > 0 && (
        <>
          <h2>Итого {money(total)}</h2>
          <p>Учебный заказ. Деньги не списываются, забирать товар не нужно.</p>
          {error && (
            <p role="alert">
              {error}{' '}
              {busy ? (
                <a href="/profile/">Мои заказы</a>
              ) : (
                <a href="/cart/">Обновить корзину</a>
              )}
            </p>
          )}
          {user.username ? (
            <button
              className="cta"
              disabled={busy || missing.length > 0}
              onClick={checkout}
            >
              Оформить заказ
            </button>
          ) : (
            <a className="cta" href="/login/?next=/cart/">
              Войти для оформления
            </a>
          )}
        </>
      )}
      <p>
        <a href="/#catalog">Вернуться в каталог</a>
      </p>
    </section>
  )
}
