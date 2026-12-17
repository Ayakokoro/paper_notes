// Set PUBLIC_SITE=true and BASE to check a public build or GitHub Pages deployment.
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'
import { existsSync } from 'node:fs'

const publicSite = process.env.PUBLIC_SITE === 'true'
const asia26 = '/papers/siggraph-asia/2026/'
const flow = '/a-unified-multi-scale-method-for-simulating-two-phase-immiscible-flows.html'
const base = new URL(process.env.BASE || (publicSite ? 'http://127.0.0.1:4174/paper_notes/' : 'http://127.0.0.1:5173/'))
if (!base.pathname.endsWith('/')) base.pathname += '/'
const exe = process.env.BROWSER_PATH || [
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe'
].find(existsSync)
const browser = await chromium.launch({ executablePath:exe })
const page = await browser.newPage({viewport:{width:1440,height:960}})
const errors = []
page.on('pageerror', e => errors.push(e.message))
page.on('console', m => {
  if (m.type() === 'error') console.warn(m.text().slice(0,180), m.location().url.slice(0,160))
})
page.on('response', r => { if (r.status() >= 400) errors.push(r.status()+' '+r.url()) })
page.setDefaultTimeout(publicSite ? 30000 : 12000)
const sel = s => page.locator(s)
const side = name => sel('.side-link').filter({hasText:name}).first().click()
const search = sel('input[aria-label="搜索论文"]')
const narrow = async () => {
  await page.setViewportSize({width:390,height:844})
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'horizontal overflow')
  await page.setViewportSize({width:1440,height:960})
}
async function checkPublicPage() {
  assert.ok(page.url().startsWith(base.href), 'outside deployment path: '+page.url())
  assert.equal(await sel('.brand').evaluate(a => a.href), base.href)
  assert.equal(await sel('.brand img').evaluate(img => img.src), new URL('mark.svg', base).href)
  assert.doesNotMatch(await sel('body').innerText(), /本地 PDF|scripts\/analyze\.py|\.venv\/Scripts/)
  const links = await sel('a[href], img[src], link[href], script[src]').evaluateAll(nodes =>
    nodes.filter(n => n instanceof HTMLElement).map(n => n.href || n.src))
  for (const href of links) {
    const url = new URL(href)
    if (url.origin !== base.origin) continue
    assert.ok(url.pathname.startsWith(base.pathname), 'outside deployment path: '+href)
    assert.doesNotMatch(url.pathname, /\/pdfs\/|\.pdf$/i)
  }
}
try {
  await page.goto(base.href)
  await page.getByTitle('网格视图').click()
  await sel('.papers.grid').waitFor()
  if (publicSite) {
    await checkPublicPage()
    await sel('a.report-link').first().click()
    await sel('.report .markdown table').first().waitFor()
    assert.equal(page.url(), new URL('reports/siggraph-asia-2026.html',base).href)
    await checkPublicPage()
    const links = await sel('.report .markdown a[href]').evaluateAll(nodes => nodes.map(a => a.href))
    const papers = links.filter(href => href.startsWith(new URL(asia26.slice(1),base).href))
    assert.equal(new Set(papers.map(href => new URL(href).pathname)).size,322)
    await narrow()
    await sel('.report .markdown a[href*="/dirichlet-splatting-"]').first().click()
    await sel('.reader article > h1').waitFor()
    assert.match(await sel('.reader article > h1').innerText(),/Dirichlet Splatting/)
    await page.getByText('返回列表').click()
    await sel('.papers').waitFor()
    await search.fill('SODF-Hair')
    await sel('.paper h2 a').first().click()
    await sel('.pending .brief').waitFor()
    assert.match(await sel('.pending .brief').innerText(),/发丝/)
    assert.match(await sel('.pending a').filter({hasText:'论文摘要'}).getAttribute('href'),/^https:\/\//)
    await checkPublicPage()
    await page.getByText('返回列表').click()
    await sel('.papers').waitFor()
    await search.fill('球面分布 发丝')
    await sel('.paper h2').filter({hasText:'Orientation Distribution'}).first().waitFor()
    await side('全部论文')
  }
  await page.getByTitle('列表视图').click()
  await sel('.papers.list').waitFor()
  await narrow()
  await sel('.pagination [title=下一页]').click()
  assert.equal(await sel('.pagination [aria-current]').innerText(), '2')
  await side('精读笔记')
  const ready = await sel('.paper h2 a').evaluateAll(links=>links.map(a=>a.href))
  assert.ok(ready.length>=4)
  if (publicSite) {
    for (const slug of ['8dna', 'gabor-fields', 'mixwell', 'homogenization-of-sand', 'videomat-']) {
      assert.ok(ready.some(url => url.includes(slug)), 'missing public note: '+slug)
    }
    assert.ok(ready.every(url => url.startsWith(new URL('papers/',base).href)))
    assert.equal(ready.filter(url => url.includes(asia26)).length,8)
    assert.ok(ready.some(url => url.endsWith(flow)))
  }
  await side('全部论文')
  await side('EGSR')
  await sel('[aria-label=年份]').selectOption('2025')
  await sel('[aria-label=发表轨道]').selectOption('Journal')
  await search.fill('VideoMat')
  assert.equal(await sel('.paper').count(),1)
  await sel('.paper .save').click()
  await side('我的收藏')
  assert.equal(await sel('.paper').count(),1)
  await page.reload()
  await sel('.paper').first().waitFor()
  await sel('button[title="取消收藏"]').first().waitFor()
  await side('我的收藏')
  await sel('.paper .save').click()
  await sel('.empty').waitFor()
  await side('全部论文')
  await search.fill('玉玺 反照率')
  await sel('.paper h2 a').first().click()
  await sel('.reader article > h1').waitFor()
  assert.match(await sel('.reader article > h1').innerText(),/8DNA/)
  await sel('pre.diagram svg').first().waitFor()
  if (publicSite) {
    await checkPublicPage()
    assert.equal(await sel('script[src$="mermaid.min.js"]').evaluate(s => s.src), new URL('mermaid.min.js',base).href)
  }
  await sel('.toc a').nth(2).click()
  await page.waitForFunction(()=>window.scrollY > 100)
  await page.getByTitle('深色模式').click()
  await sel('html.dark').waitFor()
  await page.getByTitle('浅色模式').click()
  await sel('.markdown img').first().click()
  await sel('dialog.zoom[open]').waitFor()
  assert.match(await sel('.zoom p').innerText(), /图 1/)
  const source = await sel('.zoom a').getAttribute('href')
  if (publicSite) assert.equal(source, 'https://cseweb.ucsd.edu/~ravir/liwensig26.pdf#page=1')
  else assert.match(source, /pdfs\/siggraph\/2026\/8dna.pdf#page=1$/)
  await page.getByRole('button',{name:'原始大小'}).click()
  assert.ok(await sel('.image-pane.native').evaluate(el => el.scrollWidth > el.clientWidth))
  await page.getByRole('button',{name:'适应窗口'}).click()
  assert.ok(await sel('.image-pane').evaluate(el => el.scrollWidth === el.clientWidth))
  await page.keyboard.press('Escape')
  await page.getByText('返回列表').click()
  await sel('.papers').waitFor()
  assert.equal(page.url(), base.href)
  assert.equal(await sel('.paper').count(),1)
  await search.fill('fast and exact winding numbers')
  await sel('.paper h2 a').first().click()
  await sel('.pending').waitFor()
  if (publicSite) {
    await checkPublicPage()
    assert.equal(await sel('.pending code').count(),0)
  } else {
    await sel('.pending code').last().waitFor()
    assert.ok((await sel('.pending').innerText()).includes('scripts/analyze.py'))
  }
  await narrow()
  for(const url of ready) {
    await page.goto(url)
    await sel('.toc a').first().waitFor()
    assert.equal(await sel('.markdown h2').count(),6)
    assert.equal(await sel('.toc a').count(),6)
    let pdf
    if (publicSite) {
      await checkPublicPage()
      if (url.includes('/8dna.html')) {
        assert.ok((await sel('.next').evaluate(a => a.href)).startsWith(new URL('papers/',base).href))
      }
      pdf = await sel('.links a').filter({hasText:'论文 PDF'}).getAttribute('href')
      assert.match(pdf, /^https?:\/\//)
      assert.notEqual(new URL(pdf).origin,base.origin)
    } else {
      pdf = await sel('a[href^="/pdfs/"]').first().getAttribute('href')
      assert.equal((await page.request.head(new URL(pdf,base).href)).status(),200)
    }
    assert.ok(await sel('mjx-container').count() > 0, 'math missing at ' + url)
    assert.equal(await sel('mjx-merror').count(),0, 'math error at ' + url)
    const figures = sel(`.markdown img[src^="${base.pathname}figures/"]`)
    if (publicSite && url.includes('videomat-')) {
      assert.equal(await sel('.markdown img').count(),0)
      for (const n of [3,6]) {
        assert.ok(await sel(`.markdown a[href="${pdf}#page=${n}"]`).count() > 0, 'missing VideoMat page '+n)
      }
    } else if (publicSite && url.endsWith(flow)) {
      assert.equal(await sel('.markdown img').count(),0)
      for (const n of [8,15]) {
        assert.ok(await sel(`.markdown a[href="${pdf}#page=${n}"]`).count() > 0, 'missing two-phase flow page '+n)
      }
    } else if (publicSite && url.includes(asia26)) {
      assert.equal(await figures.count(),2, 'expected two figures at '+url)
    } else if (/8dna|videomat|gabor-fields|homogenization-of-sand|mixwell/.test(url)) {
      assert.ok(await figures.count() >= 2, 'missing figures at '+url)
    }
    for (const image of await figures.all()) {
      const info = await image.evaluate(async img => {
        await img.decode()
        const source = img.closest('p').nextElementSibling.querySelector('em a')
        return {width:img.naturalWidth, href:source?.getAttribute('href')}
      })
      assert.ok(info.width > 0)
      assert.ok(info.href?.startsWith(pdf+'#page='), 'missing PDF page at '+url)
    }
    if (publicSite ? url.includes('8dna') : url.includes('videomat-')) {
      await page.setViewportSize({width:390,height:844})
      await figures.first().press('Enter')
      await sel('dialog.zoom[open]').waitFor()
      await sel('.image-pane img').click()
      assert.ok(await sel('.image-pane.native').evaluate(el => el.scrollWidth > el.clientWidth))
      await page.getByRole('button',{name:'关闭插图'}).click()
    }
    for(const diagram of await sel('pre.diagram').all()) await diagram.locator('svg').waitFor()
    await narrow()
    console.log('read',url)
  }
  if (publicSite) {
    await sel('.brand').click()
    await sel('.papers').waitFor()
    assert.equal(page.url(),base.href)
    await checkPublicPage()
  }
  assert.deepEqual(errors,[])
  console.log('All browser checks passed')
} finally { await browser.close() }
