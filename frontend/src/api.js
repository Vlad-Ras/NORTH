let csrf
export async function api(path, body, json = false) {
  const response = await fetch(
    '/api/' + path,
    body
      ? {
          method: 'POST',
          body: json
            ? JSON.stringify(body)
            : body instanceof FormData
              ? body
              : new URLSearchParams(body),
          headers: {
            'X-CSRFToken': csrf,
            ...(json && { 'Content-Type': 'application/json' }),
          },
        }
      : {},
  )
  const data = response.headers
    .get('content-type')
    ?.includes('application/json')
    ? await response.json()
    : null
  if (!response.ok || !data) {
    if (response.status === 404) throw new Error('Страница недоступна.')
    if (response.status === 403)
      throw new Error('Нет доступа. Обновите страницу и проверьте вход.')
    const message =
      data &&
      Object.values(data)
        .flat()
        .find((v) => typeof v === 'string')
    throw new Error(
      message || 'Проверьте заполненные поля и повторите попытку.',
    )
  }
  if (data.csrf) csrf = data.csrf
  return data
}

export function date(value) {
  return new Date(value).toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}
export const money = (n) => n.toLocaleString('ru-RU') + ' ₽'
