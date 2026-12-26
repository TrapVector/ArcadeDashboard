const venueDateFormat = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'Europe/London',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
})

/** The calendar date at the venue, as YYYY-MM-DD, whatever time zone the tablet is set to. */
export function venueDate(moment: Date): string {
  const parts = Object.fromEntries(
    venueDateFormat.formatToParts(moment).map(({ type, value }) => [type, value]),
  )
  return [parts['year'], parts['month'], parts['day']].join('-')
}
