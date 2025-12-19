from settings import *
from main import *
import pygame



class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.image.load(join('images', 'player', '0.png')).convert_alpha
        self.rect = self.image.get_frect(center = pos)
        dt = self.clock.tick() / 1000 # sets up delta time

        # movement
        self.direction = pygame.Vector2(1, 0)
        self.speed = 500

    def input(self):
        pass

    def move(self):
        self.rect.center += self.direction * self.speed * dt

    def update(self, dt):
        self.input()
        self.move(dt)