from vpython import *
from random import uniform

R = 8.314  # Ideal gas constant
k = 1.381e-23  # Boltzmann's constant

canvas(width=640, height=640, align="right")
g1 = graph(title="Pressure vs time", xtitle="time", ytitle="Pressure")
p_curve = gcurve(color=color.blue)


class Gas:

    def __init__(self, n, p_color):
        self.particles = []
        self.n_particles = n
        for i in range(self.n_particles):
            particle = sphere(
                pos=vector(uniform(-0.5, 0.5), uniform(-0.5, 0.5), uniform(-0.5, 0.5)),
                radius=0.02,
                color=p_color,
                velocity=vector(uniform(-1, 1), uniform(-1, 1), uniform(-1, 1)),
                make_trail=False,
            )
            self.particles.append(particle)


class Container:
    def __init__(self, w, h):
        self.container_width = w
        self.container_height = h

        self.backWall = box(
            pos=vector(0, 0, -self.container_width / 2),
            size=vector(self.container_width, self.container_height, 0.02),
        )

        self.leftWall = box(
            pos=vector(-self.container_width / 2, 0, 0),
            size=vector(0.02, self.container_height, self.container_width),
        )

        self.rightWall = box(
            pos=vector(self.container_width / 2, 0, 0),
            size=vector(0.02, self.container_height, self.container_width),
        )

        self.bottomWall = box(
            pos=vector(0, -self.container_height / 2, 0),
            size=vector(self.container_width, 0.02, self.container_width),
        )

        self.topWall = box(
            pos=vector(0, self.container_height / 2, 0),
            size=vector(self.container_width, 0.02, self.container_width),
        )


class Model:

    def __init__(self, n_molecules, p_color, speed, mass, temp):
        self.speed = speed
        self.particle_color = p_color
        self.number_of_particles = n_molecules
        self.mass = mass
        self.temperature = temp
        self.cont = Container(4, 4)
        self.volume = self.cont.container_height * self.cont.container_width**2
        self.gas = Gas(self.number_of_particles, self.particle_color)

        wtext(text="\n\nContainer Size")
        self.box_slider = slider(
            min=1.3, max=4, value=4, step=0.01, bind=self.box_adjust
        )

        wtext(text="\n\nTemperature")
        self.temp_slider = slider(
            min=1, max=2000, value=50, step=2, bind=self.temp_adjust
        )
        self.temp_caption = wtext(text=str(self.temp_slider.value) + "K\n")

        wtext(text="\nParticles")
        self.particle_slider = slider(
            min=10, max=100, value=10, step=2, bind=self.particle_adjust
        )

        wtext(text="\n\nMolar Mass")
        self.mass_slider = slider(
            min=1, max=222, value=2, step=0.1, bind=self.mass_adjust
        )
        self.mass_caption = wtext(text=str(self.mass_slider.value) + "gram\n")

    def gen_gas(self):
        for particle in self.gas.particles:
            particle.visible = False
            del particle
        self.gas = Gas(self.number_of_particles, self.particle_color)

    def detect_collision(self, ball):
        if (abs(ball.pos.x) + ball.radius) >= abs(self.cont.topWall.size.x / 2):
            ball.velocity.x = -ball.velocity.x

        if (abs(ball.pos.y) + ball.radius) >= abs(self.cont.leftWall.size.y / 2):
            ball.velocity.y = -ball.velocity.y

        if (abs(ball.pos.z) + ball.radius) >= abs(self.cont.bottomWall.size.z / 2):
            ball.velocity.z = -ball.velocity.z

    def run(self):
        dt = 0.002
        t = 0
        scene.autoscale = False

        while True:
            rate(self.speed)
            press = self.number_of_particles * R * self.temperature / self.volume
            p_curve.plot(t, press)
            for particle in self.gas.particles:
                particle.pos += particle.velocity * dt
                self.detect_collision(particle)
                t += dt

    def mass_adjust(self):
        self.mass = self.mass_slider.value
        self.mass_caption.text = str(self.mass_slider.value) + "gram\n"
        self.speed = sqrt((3 * R * self.temperature * 1000) / self.mass)

    def temp_adjust(self):
        self.temperature = self.temp_slider.value
        self.speed = sqrt((3 * R * self.temperature * 1000) / self.mass)
        r = (self.temperature - self.temp_slider.min) / (
            self.temp_slider.max - self.temp_slider.min
        )  # red component
        for b in self.gas.particles:
            b.color = vector(r, 0, 1 - r)
            self.particle_color = vector(r, 0, 1 - r)
        self.temp_caption.text = str(self.temp_slider.value) + "K\n"

    def box_adjust(self):
        width = self.box_slider.value
        ratio = self.cont.container_height / self.cont.container_width
        height = ratio * width
        self.volume = height * width**2
        self.cont.topWall.size = vector(width, 0.02, width)
        self.cont.topWall.pos = vector(0, height / 2, 0)

        self.cont.bottomWall.size = vector(width, 0.02, width)
        self.cont.bottomWall.pos = vector(0, -height / 2, 0)

        self.cont.leftWall.size = vector(0.02, height, width)
        self.cont.leftWall.pos = vector(-width / 2, 0, 0)

        self.cont.rightWall.size = vector(0.02, height, width)
        self.cont.rightWall.pos = vector(width / 2, 0, 0)

        self.cont.backWall.size = vector(width, height, 0.02)
        self.cont.backWall.pos = vector(0, 0, -width / 2)
        self.gen_gas()

    def particle_adjust(self):
        self.number_of_particles = self.particle_slider.value
        self.gen_gas()


def main():
    model = Model(n_molecules=10, p_color=vector(0, 0, 1), speed=50, mass=2, temp=50)
    model.run()


if __name__ == "__main__":
    main()
