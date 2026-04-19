export const createObjectMarker = ({ mapglApi, map, object, onClick }) => {
  if (object?.lat == null || object?.lng == null) {
    return null
  }

  const marker = new mapglApi.Marker(map, {
    coordinates: [object.lng, object.lat],
    color: '#1677ff',
  })

  marker.on('click', () => onClick(object))

  return marker
}
