const dark = '#25332e'
const shapes = {
  tent: (
    <>
      <path d="M12 142Q57 38 114 35Q203 20 268 141L119 160Z" />
      <path fill="#0003" d="M12 142Q61 32 114 35Q66 76 90 150Z" />
      <path fill="#fff3" d="M114 35Q170 64 179 143L255 140Q190 24 114 35" />
      <path
        d="M51 148Q99 42 152 51Q197 51 228 146"
        stroke={dark}
        strokeWidth="3"
        fill="none"
      />
      <path fill={dark} d="M81 148Q127 15 190 148Z" />
      <path fill="#43524c" d="M93 146Q129 50 176 146Z" />
      <path d="M129 77L140 149 96 151Z" />
      <path d="M12 139L120 150 268 137 264 146 120 161 13 147Z" fill={dark} />
      <path
        d="M7 155L72 52M203 64L276 153M116 36L120 157"
        stroke="#382c1e"
        fill="none"
      />
      <path d="M71 80l11 -14 10 14h-5l-5 -7 -5 7z" fill="#fff" />
    </>
  ),
  pack: (
    <>
      <rect x="81" y="58" width="118" height="99" rx="18" fill={dark} />
      <path
        d="M126 26v-8q14-12 28 0v8"
        stroke={dark}
        strokeWidth="6"
        fill="none"
      />
      <rect x="91" y="22" width="98" height="145" rx="23" />
      <rect x="92" y="25" width="96" height="139" rx="23" fill="#0002" />
      <rect x="102" y="68" width="76" height="86" rx="16" />
      <path d="M91 46Q140 67 189 46L191 58Q140 80 89 58Z" fill={dark} />
      <rect x="87" y="22" width="106" height="34" rx="15" />
      <path
        d="M109 45v87m62-87v87M82 84h22m71 0h23M83 125h23m67 0h24"
        stroke={dark}
        strokeWidth="7"
      />
      <path d="M104 71h10v10h-10zm62 0h10v10h-10z" fill="#c4b598" />
      <path
        d="M116 100l50 30h-50l50-30z"
        stroke="#eee1bd"
        strokeWidth="2"
        fill="none"
      />
      <path d="M128 37l12-10 12 10-12 10Z" fill="#e1ae65" />
    </>
  ),
  bottle: (
    <g transform="rotate(12 140 90)">
      <rect x="113" y="13" width="54" height="44" rx="7" fill={dark} />
      <rect x="114" y="42" width="52" height="11" fill="#b4b2a7" />
      <rect x="109" y="49" width="62" height="119" rx="12" />
      <path fill="#ffffff38" d="M116 55h9v106h-9Z" />
      <path fill="#0002" d="M153 49q18 0 18 12v95q0 12-18 12Z" />
      <path d="M110 158h60q0 10-10 10h-40q-10 0-10-10" fill={dark} />
      <text
        fontSize="11"
        fontWeight="bold"
        transform="translate(145 133) rotate(-90)"
        fill="white"
      >
        NORTH
      </text>
    </g>
  ),
  mat: (
    <g transform="rotate(-27 140 90)">
      <rect x="46" y="52" width="188" height="80" rx="21" />
      <rect x="48" y="95" width="167" height="36" rx="12" fill="#0002" />
      <path
        d="M62 64h147m-157 8h152M50 80h160M50 89h160"
        stroke="#fff3"
        strokeWidth="3"
      />
      <path d="M86 52v80m85-80v80" stroke={dark} strokeWidth="12" />
      <ellipse cx="221" cy="92" rx="24" ry="40" />
      {[21, 15, 9, 3].map((r) => (
        <ellipse
          key={r}
          cx="221"
          cy="92"
          rx={r}
          ry={r * 1.65}
          fill="none"
          stroke="#0005"
          strokeWidth="3"
        />
      ))}
    </g>
  ),
}
export default function Gear({ product }) {
  return (
    <svg
      viewBox="0 0 280 180"
      className={product.color}
      aria-hidden="true"
      fill="currentColor"
    >
      <ellipse cx="140" cy="159" rx="91" ry="7" fill="#202c2417" />
      {shapes[product.image]}
    </svg>
  )
}
