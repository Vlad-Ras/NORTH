import {
  Mountain,
  Map,
  ShoppingBag,
  UserRound,
  LayoutGrid,
  PackageCheck,
  UserPlus,
} from 'lucide-react'
export default function MainLayout({ user, count, children }) {
  return (
    <>
      <header>
        <div className="wrap bar">
          <a className="brand" href="/">
            <Mountain size={35} strokeWidth={2.6} />
            NORTH
          </a>
          <nav>
            <a href="/#catalog">
              <LayoutGrid />
              Каталог
            </a>
            <a href="/tours/">
              <Map />
              Туры
            </a>
            {user.staff && (
              <a href="/manage/">
                <PackageCheck />
                Заказы
              </a>
            )}
            <a href={user.username ? '/profile/' : '/login/'}>
              <UserRound />
              {user.username ? 'Кабинет' : 'Войти'}
            </a>
            {!user.username && (
              <a href="/register/">
                <UserPlus />
                Регистрация
              </a>
            )}
            <a href="/cart/">
              <ShoppingBag />
              Корзина ({count})
            </a>
          </nav>
        </div>
      </header>
      <main className="wrap">{children}</main>
      <footer className="wrap">
        <b>NORTH</b>
        <span>Учебный магазин · Петрозаводск</span>
      </footer>
    </>
  )
}
