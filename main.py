import pygame
from os.path import join
from pytmx.util_pygame import load_pygame  

WINDOWS_WIDTH, WINDOWS_HEIGHT = 1280, 720
TILE_SIZE = 16

class Camera(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.surface = pygame.display.get_surface()

        # Character centered camera initialization
        self.offset = pygame.math.Vector2()
        self.cam_w = self.surface.get_size()[0] // 2
        self.cam_h = self.surface.get_size()[1] // 2

        # Ground initialization (optional - remove if you don't have a ground image)
        # self.ground_surf = pygame.image.load('graphics/ground.png').convert()
        # self.ground_rect = self.ground_surf.get_rect(center =(0, 0))
    
    def centered_player_cam(self, target):
        self.offset.x = target.rect.centerx - self.cam_w
        self.offset.y = target.rect.centery - self.cam_h

    def custom_draw(self, player):
        # Update camera offset based on player position
        self.centered_player_cam(player)

        # Clear screen with background color
        self.surface.fill('#4F42B5')

        # Draw all sprites EXCEPT player first
        for sprite in sorted(self.sprites(), key=lambda sprite: sprite.rect.centery):
            if sprite != player:  # Skip the player for now
                offset_pos = sprite.rect.topleft - self.offset
                self.surface.blit(sprite.image, offset_pos)
    
    # Draw player LAST (on top of everything)
        offset_pos = player.rect.topleft - self.offset
        self.surface.blit(player.image, offset_pos)
    


class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(topleft=pos)


class Game:
    def __init__(self):
        pygame.init()
        self.display_surface = pygame.display.set_mode((WINDOWS_WIDTH, WINDOWS_HEIGHT))
        pygame.display.set_caption("Submarine V2")
        self.clock = pygame.time.Clock()
        self.running = True

        # Use Camera instead of regular sprite group for visible sprites
        self.visible_sprites = Camera()
        self.collision_sprites = pygame.sprite.Group()

        self.setup()
        self.player = Player((70, 300), self.visible_sprites, self.collision_sprites)  # spawnpoint

    def setup(self):
        map = load_pygame(join('data', 'map', 'demo2map.tmx'), load_all=False) 
        
        # FIX: Your condition is wrong - use 'or' and check each layer separately
        for layer in map.visible_layers:
            if layer.name == 'Tile Layer 1' or layer.name == 'Tile Layer 2' or layer.name == 'Tile Layer 3':  
                for x, y, surf in layer.tiles():
                    pos = (x * TILE_SIZE, y * TILE_SIZE)
                    Tile(pos=pos, surf=surf, groups=self.visible_sprites)
        
        for obj in map.get_layer_by_name('Object Layer 1'):
            # Try to get a surface for this object
            surf = None
            
            # Check for tile image first
            if obj.image is not None:
                surf = obj.image
            # If no image but has width/height, it's a shape object
            elif hasattr(obj, 'width') and hasattr(obj, 'height'):
                width = max(1, int(obj.width))
                height = max(1, int(obj.height))
                surf = pygame.Surface((width, height))
                surf.set_alpha(0)  # Make invisible
                
                # Optional: For debugging, make it visible
                # surf.fill((255, 0, 0, 128))  # Red with 50% transparency
            
            if surf is not None:
                # Add collision objects to BOTH groups so they're drawn AND collide
                CollisionSprite((obj.x, obj.y), surf, (self.visible_sprites, self.collision_sprites))
            else:
                print(f"Warning: Could not create collision for object at ({obj.x}, {obj.y})")

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            # Update
            self.visible_sprites.update(dt)

            # Draw using camera
            self.visible_sprites.custom_draw(self.player)
            
            pygame.display.update()

        pygame.quit()


class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites):
        super().__init__(groups)
        self.image = pygame.image.load(join('images', 'player', '0.png')).convert_alpha()
        self.rect = self.image.get_rect(center=pos)
        self.hitbox_rect = self.rect.inflate(0, 0)

        # movement
        self.direction = pygame.Vector2()
        self.speed = 500  # movement speed
        self.collision_sprites = collision_sprites

    def input(self):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])  # horizontal movement controls
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])  # vertical movement controls
        self.direction = self.direction.normalize() if self.direction else self.direction  # to correct diagonal movement speed

    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision('horizontal')
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.collision('vertical')
        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == 'horizontal':
                    if self.direction.x > 0: 
                        self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0:
                        self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y < 0:
                        self.hitbox_rect.top = sprite.rect.bottom
                    if self.direction.y > 0:
                        self.hitbox_rect.bottom = sprite.rect.top

    def update(self, dt):
        self.input()
        self.move(dt)


class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(topleft=pos)


if __name__ == "__main__":
    Game().run()