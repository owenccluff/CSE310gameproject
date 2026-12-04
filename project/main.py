"""
Platformer Template

If Python and Arcade are installed, this example can be run from the command line with:
python -m arcade.examples.template_platformer
"""
import arcade
from arcade.types import Color

# --- Constants
WINDOW_TITLE = "Tiny Seeking the Pearl Adventure"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

# Constants used to scale our sprites from their original size
CHARACTER_SCALING = 0.25
TILE_SCALING = 0.5
COIN_SCALING = 0.125
SPRITE_PIXEL_SIZE = 128
GRID_PIXEL_SIZE = SPRITE_PIXEL_SIZE * TILE_SCALING
BACKGROUND_SCALING = 1.0

# Movement speed of player, in pixels per frame
PLAYER_MOVEMENT_SPEED = 10
GRAVITY = 1
PLAYER_JUMP_SPEED = 20

# Camera constants
FOLLOW_DECAY_CONST = 0.3  # get within 1% of the target position within 2 seconds

# Sprite Info
NORMAL_SPRITE = "project/assets/SeekingthePearlIdle.png"
HAPPY_SPRITE = "project/assets/SeekingthePearlHappy.png"
COIN_SPRITE = "project/assets/carat.png"
BACKGROUND_SPRITE = "project/assets/tracenbackground.jpg"

class MenuView(arcade.View):
    def on_draw(self):
        self.clear()

        arcade.draw_text(
            "Tiny Seeking the Pearl Adventure",
            640,
            400,
            arcade.color.WHITE,
            40,
            anchor_x="center",
        )

        arcade.draw_text(
            "Press E for easy mode or H for hard mode",
            640,
            300,
            arcade.color.WHITE,
            24,
            anchor_x="center",
        )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.E:
            game = GameView(difficulty="easy")
            game.reset()
            self.window.show_view(game)
        elif key == arcade.key.H:
            game = GameView(difficulty="hard")
            game.reset()
            self.window.show_view(game)
        

class GameView(arcade.View):
    """
    Main application class.
    """

    def __init__(self, difficulty = "easy"):
        super().__init__()


        self.difficulty = difficulty

        self.controls_display = arcade.Text(
            "Controls: Arrow keys/WASD to move, R to reset, ESC to return to menu",
            x=10,
            y=WINDOW_HEIGHT - 30,
            color=arcade.csscolor.WHITE,
            font_size=18,
        )
        self.controls_shadow = arcade.Text(
            "Controls: Arrow keys/WASD to move, R to reset, ESC to return to menu",
            x=12,
            y=WINDOW_HEIGHT - 32,
            color=arcade.csscolor.BLACK,
            font_size=18,
        )

        self.background_sprite = arcade.Sprite(BACKGROUND_SPRITE)

        self.background_sprite.center_x = WINDOW_WIDTH / 2
        self.background_sprite.center_y = WINDOW_HEIGHT / 2
        self.background_sprite.width = WINDOW_WIDTH
        self.background_sprite.height = WINDOW_HEIGHT + 100  # Add extra height to cover the top of the screen

        self.background_list = arcade.SpriteList()
        self.background_list.append(self.background_sprite)

        # A Camera that can be used for scrolling the screen
        self.camera_sprites = arcade.Camera2D()

        # A rectangle that is used to constrain the camera's position.
        # we update it when we load the tilemap
        self.camera_bounds = self.window.rect

        # A non-scrolling camera that can be used to draw GUI elements
        self.camera_gui = arcade.Camera2D()

        # The scene which helps draw multiple spritelists in order.
        self.scene = self.create_scene()

        # Set up the player, specifically placing it at these coordinates.
        self.coin_texture = arcade.load_texture(COIN_SPRITE)
    
        self.normal_texture = arcade.load_texture(NORMAL_SPRITE)
        self.normal_left_texture = self.normal_texture.flip_left_right()
    
        self.happy_texture = arcade.load_texture(HAPPY_SPRITE)
        self.happy_left_texture = self.happy_texture.flip_left_right()
    
        self.player_sprite = arcade.Sprite(
        self.normal_texture,
        scale=CHARACTER_SCALING,
        )
    
        self.facing_left = False

        self.texture_timer = 0.0

        # Our physics engine
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite, gravity_constant=GRAVITY, walls=self.scene["Platforms"]
        )

        # Keep track of the score
        self.score = 0

        # What key is pressed down?
        self.left_key_down = False
        self.right_key_down = False

        # Text object to display the score
        self.score_display = arcade.Text(
            "Score: 0",
            x=10,
            y=10,
            color=arcade.csscolor.WHITE,
            font_size=18,
        )

    def create_scene(self) -> arcade.Scene:
        """Load the tilemap and create the scene object."""
        # Our TileMap Object
        # Layer specific options are defined based on Layer names in a dictionary
        # Doing this will make the SpriteList for the platforms layer
        # use spatial hashing for collision detection.
        layer_options = {
            "Platforms": {
                "use_spatial_hash": True,
            },
        }
        tile_map = arcade.load_tilemap(
            ":resources:tiled_maps/map.json",
            scaling=TILE_SCALING,
            layer_options=layer_options,
        )

        self.boundary_walls = arcade.SpriteList()
        if self.difficulty == "easy":
            wall_width = 20
            map_width = tile_map.width * GRID_PIXEL_SIZE
            map_height = tile_map.height * GRID_PIXEL_SIZE

            left_wall = arcade.SpriteSolidColor(
                wall_width,
                int(WINDOW_HEIGHT),
                center_x=-wall_width / 2,
                center_y=map_height / 2,
                color=(0,0,0,0)
            )
            right_wall = arcade.SpriteSolidColor(
                wall_width,
                int(WINDOW_HEIGHT),
                center_x=map_width + wall_width / 2,
                center_y=map_height / 2,
                color=(0,0,0,0)
            )
            self.boundary_walls.append(left_wall)
            self.boundary_walls.append(right_wall)

        # Set the window background color to the same as the map if it has one
        if tile_map.background_color:
            self.window.background_color = Color.from_iterable(tile_map.background_color)

        # Use the tilemap's size to correctly set the camera's bounds.
        # Because how how shallow the map is we don't offset the bounds height
        self.camera_bounds = arcade.LRBT(
            self.window.width/2.0,
            tile_map.width * GRID_PIXEL_SIZE - self.window.width/2.0,
            self.window.height/2.0,
            tile_map.height * GRID_PIXEL_SIZE
        )


        # Our Scene Object
        # Initialize Scene with our TileMap, this will automatically add all layers
        # from the map as SpriteLists in the scene in the proper order.
        return arcade.Scene.from_tilemap(tile_map)

    def reset(self):
        """Reset the game to the initial state."""
        self.score = 0
        # Load a fresh scene to get the coins back
        self.scene = self.create_scene()
        for coin in self.scene["Coins"]:
            coin.texture = self.coin_texture
            coin.scale = COIN_SCALING
        walls = [self.scene["Platforms"]]

        if self.difficulty == "easy":
            walls.append(self.boundary_walls)

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite, gravity_constant=GRAVITY, walls=walls
        )
        # Move the player to start position
        self.player_sprite.position = (128, 128)
        # Add the player to the scene
        self.scene.add_sprite("Player", self.player_sprite)

    def on_draw(self):
        """Render the screen."""

        # Clear the screen to the background color
        self.clear()

        with self.camera_gui.activate():
            # Draw the background sprite with the GUI camera
            self.background_list.draw()

        # Draw the map with the sprite camera
        with self.camera_sprites.activate():
            # Draw our Scene
            # Note, if you a want pixelated look, add pixelated=True to the parameters
            self.scene.draw()

        # Draw the score with the gui camera
        with self.camera_gui.activate():
            # Draw our score on the screen. The camera keeps it in place.
            self.score_display.text = f"Score: {self.score}"
            self.score_display.draw()
            self.controls_shadow.draw()
            self.controls_display.draw()

    def update_player_speed(self):
        # Calculate speed based on the keys pressed
        self.player_sprite.change_x = 0

        if self.left_key_down and not self.right_key_down:
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED
        elif self.right_key_down and not self.left_key_down:
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed."""

        # Jump
        if key == arcade.key.UP or key == arcade.key.W:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED

        # Left
        elif key in (arcade.key.LEFT, arcade.key.A):
            self.left_key_down = True
            self.update_player_speed()

        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.right_key_down = True
            self.update_player_speed()

        if key == arcade.key.R:
            self.reset()   
            return

        if key == arcade.key.ESCAPE:
            self.window.show_view(MenuView())
            return

    def on_key_release(self, key, modifiers):
        """Called when the user releases a key."""
        if key == arcade.key.LEFT or key == arcade.key.A:
            self.left_key_down = False
            self.update_player_speed()
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.right_key_down = False
            self.update_player_speed()

    def center_camera_to_player(self):
        # Move the camera to center on the player
        self.camera_sprites.position = arcade.math.smerp_2d(
            self.camera_sprites.position,
            self.player_sprite.position,
            self.window.delta_time,
            FOLLOW_DECAY_CONST,
        )

        # Constrain the camera's position to the camera bounds.
        self.camera_sprites.view_data.position = arcade.camera.grips.constrain_xy(
            self.camera_sprites.view_data, self.camera_bounds
        )

    def on_update(self, delta_time: float):
        """Movement and game logic"""
        self.update_player_speed()
        # Move the player with the physics engine
        self.physics_engine.update()

        # See if we hit any coins
        coin_hit_list = arcade.check_for_collision_with_list(
            self.player_sprite, self.scene["Coins"]
        )

        # Loop through each coin we hit (if any) and remove it
        for coin in coin_hit_list:
            # Remove the coin
            coin.remove_from_sprite_lists()
            # Add one to the score
            self.score += 1

            self.texture_timer = 0.5  # Set the timer to 0.5 seconds

        # Update the texture timer
        if self.texture_timer > 0:
            self.texture_timer -= delta_time
            if self.texture_timer <= 0:
                self.texture_timer = 0
                self.update_player_texture()
        # Position the camera
        self.center_camera_to_player()

        self.update_player_texture()

    def on_resize(self, width: int, height: int):
        """ Resize window """
        super().on_resize(width, height)
        # Update the cameras to match the new window size
        self.camera_sprites.match_window()
        # The position argument keeps `0, 0` in the bottom left corner.
        self.camera_gui.match_window(position=True)

    def update_player_texture(self):
        if self.player_sprite.change_x < 0:
            self.facing_left = True
        elif self.player_sprite.change_x > 0:
            self.facing_left = False

        if self.texture_timer > 0:
            if self.facing_left:
                self.player_sprite.texture = self.happy_left_texture
            else:
                self.player_sprite.texture = self.happy_texture
        else:
            if self.facing_left:
                self.player_sprite.texture = self.normal_left_texture
            else:
                self.player_sprite.texture = self.normal_texture


def main():
    """Main function"""
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    window.show_view(MenuView())
    arcade.run()


if __name__ == "__main__":
    main()