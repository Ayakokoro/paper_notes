// The public build consumes only the Git-tracked snapshot, even on a PC with local PDFs.
process.env.VITE_PUBLIC_SITE = 'true'
const { build, serve } = await import('vitepress')
if (process.argv[2] === 'preview') {
  await serve({ root: 'docs', host: '127.0.0.1', port: 4174 })
} else {
  await build('docs')
}
