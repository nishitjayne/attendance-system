const $ = (q) => document.querySelector(q)
const video = $('#video')
const overlay = $('#overlay')
const toggle = $('#toggle')
const save = $('#enrol button')
const say = (text) => { $('#status').textContent = text }
const wait = (ms) => new Promise((done) => setTimeout(done, ms))
let running = false

async function send(path, options) {
  const res = await fetch(path, options)
  const data = res.status === 204 ? null : await res.json()
  if (!res.ok) throw new Error(data.error ?? 'Something went wrong')
  return data
}

function picture() {
  const canvas = document.createElement('canvas')
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
  canvas.getContext('2d').drawImage(video, 0, 0)
  return new Promise((done) => canvas.toBlob(done, 'image/jpeg', 0.9))
}

async function refresh() {
  const { people } = await send('/api/today')
  $('#present').textContent = people.filter((p) => p.time).length
  $('#total').textContent = people.length
  $('#people').replaceChildren(...people.map((p) => {
    const row = document.createElement('li')
    const who = document.createElement('span')
    who.className = 'who'
    who.textContent = `${p.name} (${p.roll})`
    const when = document.createElement('span')
    when.className = p.time ? 'here' : 'away'
    when.textContent = p.time ? `Present ${p.time.slice(0, 5)}` : 'Absent'
    const remove = document.createElement('button')
    remove.className = 'quiet'
    remove.textContent = 'Remove'
    remove.setAttribute('aria-label', `Remove ${p.name}`)
    remove.onclick = async () => {
      if (!confirm(`Remove ${p.name}, their face data and their attendance?`)) return
      try {
        await send(`/api/people/${encodeURIComponent(p.roll)}`, { method: 'DELETE' })
        await refresh()
      } catch (err) { say(err.message) }
    }
    row.append(who, when, remove)
    return row
  }))
}

function draw(faces) {
  overlay.width = video.videoWidth
  overlay.height = video.videoHeight
  const g = overlay.getContext('2d')
  g.lineWidth = 4
  g.font = '700 24px system-ui'
  // the server shrinks large pictures, so boxes are scaled back up
  const scale = Math.max(1, Math.max(video.videoWidth, video.videoHeight) / 960)
  for (const { box, name } of faces) {
    const [x, y, w, h] = box.map((n) => n * scale)
    g.strokeStyle = g.fillStyle = name ? '#3ddc84' : '#ffb020'
    g.strokeRect(x, y, w, h)
    g.fillText(name ?? 'Not enrolled', x, Math.max(26, y - 10))
  }
}

async function watch() {
  while (running) {
    try {
      const body = new FormData()
      body.append('photo', await picture())
      const { faces } = await send('/api/mark', { method: 'POST', body })
      if (!running) break
      draw(faces)
      const names = faces.filter((f) => f.name).map((f) => f.name)
      say(names.length ? `Hello ${names.join(', ')}` : faces.length ? 'Face not enrolled' : 'Looking for faces')
      if (names.length) await refresh()
    } catch (err) { say(err.message) }
    await wait(700)
  }
  draw([])
}

toggle.onclick = () => {
  running = !running
  toggle.textContent = running ? 'Stop attendance' : 'Start attendance'
  save.disabled = running
  if (running) watch()
  else say('Stopped')
}

$('#enrol').onsubmit = async (event) => {
  event.preventDefault()
  const body = new FormData(event.target)
  save.disabled = toggle.disabled = true
  try {
    for (let i = 1; i <= 5; i++) {
      say(`Picture ${i} of 5, turn your head slightly`)
      body.append('photos', await picture())
      await wait(500)
    }
    await send('/api/people', { method: 'POST', body })
    say(`${body.get('name')} is enrolled`)
    event.target.reset()
    await refresh()
  } catch (err) { say(err.message) } finally { save.disabled = toggle.disabled = false }
}

refresh().catch((err) => say(err.message))
try {
  video.srcObject = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })
  await new Promise((done) => { video.onloadeddata = done })
  toggle.disabled = save.disabled = false
  say('Camera ready')
} catch {
  say('Allow the camera for this page, then reload')
}
