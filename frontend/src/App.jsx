import { useEffect, useState } from 'react'
import { api } from './api'
import MainLayout from './layouts/MainLayout'
import Tours from './pages/Tours'
import Home from './pages/Home'
import Account from './pages/Account'
import Cart from './pages/Cart'
import Orders from './pages/Orders'

const path = location.pathname
function readCart() {
  try {
    const saved = JSON.parse(localStorage.getItem('north-cart') || '{}')
    return Object.fromEntries(
      Object.entries(saved).filter(
        ([id, q]) =>
          /^[1-9]\d{0,11}$/.test(id) && Number.isInteger(q) && q > 0 && q <= 20,
      ),
    )
  } catch {
    return {}
  }
}
export default function App() {
  const [user, setUser] = useState(null)
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState(readCart)
  const [storageError, setStorageError] = useState('')
  const [error, setError] = useState('')
  useEffect(() => {
    Promise.all([api('session/'), api('products/')])
      .then(([session, data]) => {
        setProducts(data.products)
        setUser(session)
      })
      .catch((e) => setError(e.message))
  }, [])
  function change(id, qty) {
    const next = { ...cart }
    if (qty) next[id] = qty
    else delete next[id]
    try {
      localStorage.setItem('north-cart', JSON.stringify(next))
      setCart(next)
      setStorageError('')
    } catch {
      setStorageError(
        'Не удалось изменить корзину. Разрешите сайту сохранять данные в браузере.',
      )
    }
  }
  if (error)
    return (
      <main role="alert">
        {error} <a href="">Повторить</a>
      </main>
    )
  if (!user) return <main>Загружаем NORTH…</main>
  const props = { cart, products, change, user }
  let page
  if (path === '/') page = <Home {...props} />
  else if (path === '/tours/') page = <Tours {...props} />
  else if (path === '/cart/') page = <Cart {...props} />
  else if (path === '/login/' || path === '/register/' || !user.username)
    page = <Account signup={path === '/register/'} />
  else if (path === '/manage/' && !user.staff)
    page = <p role="alert">У вас нет доступа к заказам других покупателей.</p>
  else page = <Orders user={user} manage={path === '/manage/'} />
  return (
    <MainLayout
      user={user}
      count={Object.values(cart).reduce((a, b) => a + b, 0)}
    >
      {storageError && <p role="alert">{storageError}</p>}
      {page}
    </MainLayout>
  )
}
