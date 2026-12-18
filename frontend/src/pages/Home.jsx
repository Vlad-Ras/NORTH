import { useState } from 'react'
import { ArrowDownRight, Plus, Check } from 'lucide-react'
import Gear from '../components/Gear'
import { money } from '../api'

export default function Home({ products, cart, change }) {
  const [category, setCategory] = useState('Все')
  const [sort, setSort] = useState('')
  const items = products.filter(
    (p) => category === 'Все' || category === p.category,
  )
  if (sort)
    items.sort((a, b) =>
      sort === 'asc' ? a.price - b.price : b.price - a.price,
    )
  return (
    <>
      <section className="hero">
        <div>
          <small>КАРЕЛИЯ &nbsp; / &nbsp; 61°47′ С. Ш.</small>
          <h1>
            Собираемся
            <br />в поход
          </h1>
          <a className="cta" href="#catalog">
            Выбрать снаряжение <ArrowDownRight />
          </a>
        </div>
      </section>
      <section id="catalog">
        <div className="row">
          <h2>Снаряжение</h2>
          <select
            aria-label="Сортировка"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="">По умолчанию</option>
            <option value="asc">Сначала дешевле</option>
            <option value="desc">Сначала дороже</option>
          </select>
        </div>
        <div className="filters">
          {['Все', ...new Set(products.map((p) => p.category))].map((c) => (
            <button
              key={c}
              aria-pressed={category === c}
              onClick={() => setCategory(c)}
            >
              {c}
            </button>
          ))}
        </div>
        {!items.length && <p>Сейчас нет товаров в продаже.</p>}
        <div className="grid">
          {items.map((p) => (
            <article key={p.id}>
              <div className="product">
                <Gear product={p} />
              </div>
              <h3>{p.name}</h3>
              <p>{p.specs}</p>
              <div className="row">
                <strong>{money(p.price)}</strong>
                {cart[p.id] ? (
                  <a
                    className="add selected"
                    href="/cart/"
                    aria-label={'В корзине: ' + p.name}
                  >
                    <Check />
                  </a>
                ) : (
                  <button
                    className="add"
                    aria-label={'Добавить: ' + p.name}
                    onClick={() => change(p.id, 1)}
                  >
                    <Plus />
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      </section>
    </>
  )
}
