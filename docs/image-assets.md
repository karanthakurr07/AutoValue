# Automotive image assets

All seven supplied files in `frontend/public/images/` are JPEGs, so they have opaque pixels and cannot provide true transparent car cutouts. The frontend does not use CSS blending or masks to fake transparency. Exterior vehicle images use `object-fit: contain` so their proportions are preserved while their current photographic backgrounds remain visible.

## Background removal still needed

- `hero-car.jpg` — main hero sedan, with a building and sunset background.
- `suv.jpg` — SUV with a studio background.
- `sedan.jpg` — sedan with a white studio background.
- `hatchback.jpg` — hatchback with a white studio background.
- `suv-rear.jpg` — SUV with an architectural background.

`interior.jpg` and `key.jpg` are interior and key-detail photographs used as editorial scene images, not exterior-car cutouts.
