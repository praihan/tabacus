"""Maya and Jo's two-person Circle."""

from scenarios.casebook import circle, member

maya = member("Maya", id=1)
jo = member("Jo", id=2)

home = circle("Home", members=(maya, jo))
