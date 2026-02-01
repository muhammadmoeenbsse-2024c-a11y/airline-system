/**
 * Airline Reservation System - Dashboard
 * Search flights (domestic / international), seat map, book/cancel, popup on booking success.
 */

const API = {
  me: () => fetch('/api/me').then(r => r.json()),
  flights: (params) => fetch('/api/flights?' + new URLSearchParams(params)).then(r => r.json()),
  seatMap: (flightId) => fetch(`/api/flights/${flightId}/seats`).then(r => r.json()),
  book: (body) => fetch('/api/book', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json()),
  cancel: (body) => fetch('/api/cancel', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json()),
  waitlist: (flightId) => fetch(`/api/flights/${flightId}/waitlist`).then(r => r.json()),
};

function $(id) {
  return document.getElementById(id);
}

// ----- User: show name in header -----
API.me().then(data => {
  if (data.user) {
    $('user-name').textContent = 'Logged in as ' + (data.user.name || data.user.email);
  }
});

// ----- Search form -----
$('search-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const params = {};
  const ft = $('flight_type').value;
  if (ft) params.flight_type = ft;
  if ($('origin').value.trim()) params.origin = $('origin').value.trim();
  if ($('destination').value.trim()) params.destination = $('destination').value.trim();
  if ($('date').value.trim()) params.date = $('date').value.trim();
  if ($('max_price').value.trim()) params.max_price = $('max_price').value.trim();
  const data = await API.flights(params);
  renderFlights(data.flights || []);
});

function renderFlights(flights) {
  const el = $('flights-list');
  if (!flights.length) {
    el.innerHTML = '<p class="empty-msg">No flights found. Try different search criteria.</p>';
    return;
  }
  el.innerHTML = flights.map(f => {
    const typeLabel = (f.flight_type === 'international') ? ' [International]' : ' [Domestic]';
    return `
    <div class="flight-item">
      <span class="id" data-flight-id="${f.flight_id}">${f.flight_id}</span>
      <span class="route">${f.origin} → ${f.destination}${typeLabel}</span>
      <span>${f.date} ${f.departure_time}</span>
      <span class="price">$${f.economy_price} (E) / $${f.business_price} (B) / $${f.first_price} (F)</span>
    </div>
  `;
  }).join('');
  el.querySelectorAll('.id').forEach(node => {
    node.addEventListener('click', () => loadSeatMap(node.dataset.flightId));
  });
}

async function loadSeatMap(flightId) {
  $('seat-map-flight').textContent = `(${flightId})`;
  const data = await API.seatMap(flightId);
  if (data.error) {
    $('seat-map').innerHTML = '<p class="empty-msg">' + data.error + '</p>';
    $('seat-legend').innerHTML = '';
    return;
  }
  const seats = data.seats || [];
  const byRow = {};
  seats.forEach(s => {
    const r = s.row;
    if (!byRow[r]) byRow[r] = [];
    byRow[r].push(s);
  });
  const rows = Object.keys(byRow).map(Number).sort((a, b) => a - b);
  let html = '';
  rows.forEach(row => {
    const rowSeats = byRow[row].sort((a, b) => a.column - b.column);
    html += '<div class="seat-row"><span class="row-label">' + row + '</span>';
    rowSeats.forEach(s => {
      const cls = s.seat_class + ' ' + (s.is_booked ? 'booked' : 'available');
      const title = s.is_booked ? (s.seat_number + ' – ' + (s.passenger_name || 'Booked')) : (s.seat_number + ' – Available');
      const letter = s.seat_number.replace(/^\d+/, '');
      html += '<span class="seat-cell ' + cls + '" title="' + title + '">' + letter + '</span>';
    });
    html += '</div>';
  });
  $('seat-map').innerHTML = html || '<p class="empty-msg">No seats.</p>';
  $('seat-legend').innerHTML = '<span>First</span><span>Business</span><span>Economy</span> • Filled = booked';
  loadWaitlist(flightId);
}

function loadWaitlist(flightId) {
  $('waitlist-flight').textContent = `(${flightId})`;
  API.waitlist(flightId).then(data => {
    const list = data.waitlist || [];
    const el = $('waitlist-content');
    if (!list.length) {
      el.innerHTML = '<p class="empty-msg">No one on waitlist.</p>';
      return;
    }
    el.innerHTML = '<ul>' + list.map(e => `<li>${e.passenger_name} (${e.passenger_email}) – ${e.requested_seat_class}</li>`).join('') + '</ul>';
  });
}

// ----- Booking success popup -----
function showBookingPopup(message) {
  const popup = $('booking-popup');
  $('popup-message').textContent = message;
  popup.classList.add('visible');
  popup.setAttribute('aria-hidden', 'false');
}

function hideBookingPopup() {
  const popup = $('booking-popup');
  popup.classList.remove('visible');
  popup.setAttribute('aria-hidden', 'true');
}

$('popup-close').addEventListener('click', hideBookingPopup);
$('booking-popup').addEventListener('click', (e) => {
  if (e.target === $('booking-popup')) hideBookingPopup();
});

// ----- Book form -----
$('book-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const resultEl = $('book-result');
  resultEl.textContent = '';
  resultEl.className = '';
  const body = {
    flight_id: $('book-flight-id').value.trim(),
    seat_number: $('book-seat').value.trim(),
    passenger_name: $('book-name').value.trim(),
    passenger_email: $('book-email').value.trim(),
    seat_class: $('book-class').value,
  };
  const res = await API.book(body);
  if (res.success) {
    const msg = res.waitlisted
      ? 'You have been added to the waitlist (FIFO). Booking ID: ' + (res.booking_id || '')
      : 'Your seat has been booked. Flight: ' + body.flight_id + ', Seat: ' + body.seat_number + '. Booking ID: ' + (res.booking_id || '');
    resultEl.className = 'success';
    resultEl.textContent = res.message;
    showBookingPopup(msg);
    if (body.flight_id) loadSeatMap(body.flight_id);
  } else {
    resultEl.className = 'error';
    resultEl.textContent = res.message || 'Booking failed.';
  }
});

// ----- Cancel form -----
$('cancel-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const resultEl = $('cancel-result');
  const body = {
    flight_id: $('cancel-flight-id').value.trim(),
    booking_id: $('cancel-booking-id').value.trim(),
    seat_number: $('cancel-seat').value.trim() || undefined,
  };
  const res = await API.cancel(body);
  resultEl.className = res.success ? 'success' : 'error';
  resultEl.textContent = res.message || (res.success ? 'Cancelled.' : 'Failed.');
  if (res.success) {
    loadSeatMap(body.flight_id);
  }
});

// ----- Initial load: show all flights -----
API.flights({}).then(data => renderFlights(data.flights || []));
