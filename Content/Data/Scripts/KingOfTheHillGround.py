import math
import sgp
from KingOfTheHillFences import FENCES
from KingOfTheHillZone import SeaLevel


#
# The fences between a bot and the spot it is sent to, and deep water on a map with a "sea"
#


class Ground :

	def __init__(self, mapname) :
		self.fences = [ (min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), x0, z0, x1, z1) for x0, z0, x1, z1 in FENCES.get(mapname, []) ]
		self.sea = SeaLevel(mapname)


	def Wet(self, ax, az, dx, dz) :
		# deep water on the way, looked at every 10 m or less; where the bot stands doesn't count
		n = int(math.hypot(dx, dz)) + 1
		for i in range(1, n + 1) :
			if sgp.HeightAt(ax + dx * i / n, az + dz * i / n) < self.sea :
				return True
		return False


	def Fence(self, a, b, longest) :
		# is there a fence, or deep water, on the first longest units of the line from a to b?
		ax, az = a
		dx, dz = b[0] - ax, b[1] - az
		d = math.hypot(dx, dz)
		if d > longest :
			dx, dz = dx * longest / d, dz * longest / d
		if self.sea is not None and self.Wet(ax, az, dx, dz) :
			return True
		x0, x1 = min(ax, ax + dx), max(ax, ax + dx)
		z0, z1 = min(az, az + dz), max(az, az + dz)
		for fx0, fx1, fz0, fz1, px, pz, qx, qz in self.fences :
			if fx1 < x0 or fx0 > x1 or fz1 < z0 or fz0 > z1 :
				continue
			# the fence's ends on different sides of the line, and the line's ends on different sides of the fence
			if (dx * (pz - az) - dz * (px - ax)) * (dx * (qz - az) - dz * (qx - ax)) > 0 :
				continue
			ex, ez = qx - px, qz - pz
			if (ex * (az - pz) - ez * (ax - px)) * (ex * (az + dz - pz) - ez * (ax + dx - px)) <= 0 :
				return True
		return False


	def Along(self, a, b, longest) :
		# b, or the point longest from a on the line to it if it is further off
		d = math.hypot(b[0] - a[0], b[1] - a[1])
		if d <= longest :
			return b
		return a[0] + (b[0] - a[0]) * longest / d, a[1] + (b[1] - a[1]) * longest / d
