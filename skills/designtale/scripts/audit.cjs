// Pass an existing Playwright page. No navigation, submission or file writes.
async function inspect(page) {
  return page.evaluate(() => {
    const issues = []
    const width = document.documentElement.clientWidth
    if (document.documentElement.scrollWidth > width + 1) issues.push('page-overflow')
    const controls = document.querySelectorAll('a[href],button,input,select,textarea,[role=button]')
    let visible = 0
    for (const element of controls) {
      const rect = element.getBoundingClientRect()
      const style = getComputedStyle(element)
      if (!rect.width || !rect.height || style.visibility !== 'visible' || element.closest('[inert]')) continue
      visible++
      const key = element.id || element.tagName + '-' + visible
      if (rect.right > width + 1 || rect.left < -1) issues.push(key + ': horizontal-edge')
      if (element.matches('input:not([type=button],[type=submit],[type=reset]),select,textarea') &&
          !element.labels?.length && !element.getAttribute('aria-label')?.trim() &&
          !element.getAttribute('aria-labelledby')?.split(/\s+/).some(id => document.getElementById(id)?.textContent.trim()) &&
          !element.title) issues.push(key + ': check-label')
      if (element.matches('[aria-invalid=true]') && element === document.activeElement &&
          parseFloat(style.outlineWidth) && parseFloat(style.borderLeftWidth) &&
          style.outlineColor !== style.borderLeftColor) issues.push(key + ': check-error-focus')
    }
    for (const img of document.images) {
      if (img.complete && img.getClientRects().length && !img.naturalWidth) issues.push('image-unavailable')
    }
    return {width, visible, issues}
  })
}

async function compact(page, selectors, {heights = [500, 420], settle = 220} = {}) {
  const size = page.viewportSize()
  if (!size || !selectors.length) throw new Error('Set a viewport and pass selectors for the active state')
  const samples = []
  try {
    for (const height of heights) {
      await page.setViewportSize({...size, height})
      await page.waitForTimeout(settle)
      const result = await page.evaluate(list => {
        const checks = list.map(selector => {
          const el = document.querySelector(selector)
          if (!el) return {selector, ok: false, reason: 'absent'}
          const r = el.getBoundingClientRect()
          const inside = r.width > 0 && r.height > 0 && r.left >= 0 && r.top >= 0 &&
            r.right <= innerWidth && r.bottom <= innerHeight
          const hit = inside && el.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2))
          return {selector, top:r.top, bottom:r.bottom, width:r.width, ok:hit, inside}
        })
        return {checks, missing:checks.filter(c => !c.ok).map(c => c.selector)}
      }, selectors)
      samples.push({height, ...result})
    }
  } finally {
    await page.setViewportSize(size)
    await page.waitForTimeout(settle)
  }
  return samples
}
module.exports = {inspect, compact}
