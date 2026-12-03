import { Link } from 'react-router-dom'
import { Clock, MapPin, CalendarClock } from 'lucide-react'
import { enabledCategories } from '../lib/pricing.js'
import { dayNum, monShort, dowShort, fmtTimeRange, fmtDateShort } from '../lib/format.js'
import { priceLine } from '../lib/share.js'

// The card on the right of the top section. It features members-only events (the member fee is the only
// category switched on), as the branch asked. Events open to non-members or students are not featured.
export const isMembersOnly = (e) => {
  const cats = enabledCategories(e)
  return cats.length === 1 && cats[0] === 'member'
}

// The next members-only event that is open for booking, or opens soon. Events come sorted by date.
export function pickNextMemberEvent(events) {
  return events.find((e) => !e.ended && (e.state === 'open' || e.state === 'soon') && isMembersOnly(e)) || null
}

export default function NextEventCard({ event, gstRate }) {
  if (!event)
    return (
      <article className="next-card next-empty">
        <span className="next-tag">Member events</span>
        <div className="next-empty-in">
          <CalendarClock size={28} />
          <div>
            <h3>New member events coming soon</h3>
            <p>The branch will add them here as soon as they open. Meanwhile, see all events below.</p>
          </div>
        </div>
      </article>
    )
  const open = event.state === 'open'
  const price = priceLine(event, gstRate)
  return (
    <article className="next-card">
      <span className="next-tag">Coming up next for members</span>
      <div className="next-row">
        <div className="next-date" aria-hidden="true">
          <b>{dayNum(event.startDate)}</b>
          <span>{monShort(event.startDate)}</span>
          <small>{dowShort(event.startDate)}</small>
        </div>
        <div className="next-info">
          <h3>
            <Link to={`/event/${event.id}`}>{event.title}</Link>
          </h3>
          <p>
            <Clock size={14} /> {fmtDateShort(event.startDate)}, {fmtTimeRange(event.startTime, event.endTime)}
          </p>
          {event.venue && (
            <p>
              <MapPin size={14} /> {event.venue}
            </p>
          )}
        </div>
      </div>
      <div className="next-foot">
        <span>{price && (price === 'Free' ? <b>Free</b> : <b>{price.replace(' per person', '')}</b>)}{price && price !== 'Free' ? ' per person' : ''}</span>
        <Link className="btn btn-primary btn-sm" to={`/event/${event.id}`} aria-label={`${open ? 'Register for' : 'View'} ${event.title}`}>
          {open ? 'Register' : 'View details'}
        </Link>
      </div>
    </article>
  )
}
