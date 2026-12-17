# Ажил 3 — Prompt болон AI-ийн санал (self-healing)

- **AI туслах:** Muse Ember 1.1 Free (OpenCode CLI, `opencode/muse-ember-1.1-free`)
- **Огноо:** 2026-12-17

## Оюутны prompt

> Доорх нь шинэчилсэн `demo-v2.html` хуудасны DOM бүтэц. Хуучин тест
> `#loginBtn` локатороор товчийг дардаг байсан ба v2 дээр
> `TimeoutError: locator.click` гарч унав (id алга болсон). Эвдэрсэн
> `#loginBtn` локаторын оронд ажиллах шинэ локатор санал болго,
> итгэлцлийн үндэслэлээ (яагаад энэ элемент мөн гэдэг) тайлбарла.
> DOM:
>
> ```html
> <form class="auth-form">
>   <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
>   <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
>   <button class="btn btn-primary" type="submit">Нэвтрэх</button>
> </form>
> ```

## AI-ийн түүхий санал

> Санал болгох локатор: `button.btn-primary`
> (Playwright: `page.locator('button.btn-primary')`)
>
> Үндэслэл: v2 DOM-д `btn-primary` класстай цорын ганц элемент нь
> «Нэвтрэх» товч байна; `type="submit"` атрибут нь түүний нэвтрэх
> товч мөн болохыг баталгаажуулдаг. Нөөц хувилбар нь
> `button[type="submit"]`. Текст нь (`Нэвтрэх`) мөн таардаг боловч
> CSS классыг ашиглавал дизайны өөрчлөлтөд текстээс илүү тогтвортой
> байна гэж үзсэн.

## Миний шалгалт (AI/өөрийн ажил ялгасан тэмдэглэл)

- Санал болгосон локатороор тусдаа тест нэмж (`tests_pw/login.spec.ts`,
  «self-healed locator» тест), v2 дээр ажиллуулж
  `results/pw-v2-healed.txt`-д **1 passed** болохыг өөрөө баталгаажуулсан.
  AI-ийн «илүү тогтвортой» гэсэн үндэслэлийг би баталгаажуулаагүй —
  зөвхөн өнөөдрийн DOM дээр ажиллаж байгааг л тест баталж байна.
- Семантик локатортой тест (`getByRole('button', { name: 'Нэвтрэх' })`)
  -ийг өөрөө нэмж, v1 болон v2 хоёуланд нь ажиллуулсан:
  `results/pw-semantic-v1.txt`, `results/pw-semantic-v2.txt` (хоёуланд нь
  **1 passed**).
