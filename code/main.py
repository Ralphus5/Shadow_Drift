from sprites import *
import settings

class Game:
# --- Define game modes ---
    def __init__(self) -> None:
        self.init_paths()
        self.init_pygame()
        self.init_menu_physics()
        self.load_settings()
        self.init_window()
        self.load_sounds()
        self.set_all_volumes()
        self.load_graphics()
        self.create_custome_events()
        self.init_game_state()
        self.init_sprites()
        self.load_save()

    def run(self) -> None:
        while True:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events_and_input()
            self.set_game_mode()
            if self.state == 'start':
                self.start_screen(dt)
            elif self.state == 'play':
                self.play_loop(dt)
            elif self.state == 'stop':
                self.pause_menu(dt)
            elif self.state == 'game_over':
                self.game_over_screen(dt)
            elif self.state == 'settings':
                self.settings_menu()
            #print_game_time(self) # DEBUGGING
            #print_track_volume(self) # DEBUGGING
            #print(self.player.speed) # DEBUGGING
            #print_sprite_counts(self) # DEBUGGING
            #show_rects(self.all_sprites, self.screen) # DEBUGGING
            self.display_controller_image(dt)
            present_frame(self)

    def handle_events_and_input(self) -> None:

        for event in pygame.event.get():
            # --- General events ---
            if event.type == pygame.QUIT:
                close_game()

            if event.type == pygame.KEYDOWN:
                if event.key == KEY_BINDINGS['fullscreen'] and not self.waiting_for_key:
                        toggle_fullscreen(self)

            # --- start state ---
            if self.state == 'start':
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN) or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.hovered):
                    title_flash(self)
                    fade_to_black(self)
                    self.requested_state = 'play'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        save_game(self)
                        close_game()
                    elif event.key == pygame.K_1:
                        if getattr(self, 'show_start_player', False):
                            delattr(self, 'show_start_player')
                        else: self.show_start_player = True
                    elif event.key == pygame.K_2:
                        if not self.start_ability and getattr(self, 'show_start_player', False):
                            self.ability_sound.play()
                            self.start_ability = True
                            self.start_ability_time = perf_counter()
                    elif event.key == pygame.K_3:
                        self.show_blueberry = True
                    elif event.key == pygame.K_4:
                        self.show_icicle = True
                    elif event.key == pygame.K_5:
                        kill_sprites(self.secret_fruits, space=self.menu_space)
                    elif event.key == pygame.K_6:
                        kill_sprites(self.secret_obstacles, space=self.menu_space)
                    else:
                        if event.key != KEY_BINDINGS['fullscreen']:
                            self.show_start_hint = True
                elif event.type == pygame.JOYBUTTONDOWN:
                    if event.button in (PAD_START_BUTTON, PAD_SELECT_BUTTON):
                        title_flash(self)
                        fade_to_black(self)
                        self.requested_state = 'play'
                    elif event.button == PAD_HOME_BUTTON:
                        save_game(self)
                        close_game()
                    else: self.show_start_hint = True

            # --- play state ---
            elif self.state == 'play':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and self.player.is_alive and self.requested_state != 'game_over':
                        self.requested_state = 'stop'

                # controller buttons
                elif event.type == pygame.JOYBUTTONDOWN:
                    if event.button == PAD_B_BUTTON:
                        self.dash_sound.play()
                        self.player.dash_lasting_timer.activate()
                        self.player.dash_use_timer.activate()
                    elif event.button == PAD_A_BUTTON:
                        self.player.activate_ability()
                    elif event.button in (PAD_START_BUTTON, PAD_SELECT_BUTTON, PAD_HOME_BUTTON) and self.player.is_alive and self.requested_state != 'game_over':
                        self.requested_state = 'stop'

                elif event.type == self.score_event:
                    STATS['score'] += 1

            # --- pause state ---
            elif self.state == 'stop':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and getattr(self, 'show_credits',False):
                        self.show_credits = False
                        self.credits_title_rect.top = WINDOW_CENTER[1]
                        for attr in ('header_counter', 'credits_instances', 'last_created'):
                            if hasattr(self, attr): delattr(self, attr)
                    if event.key == pygame.K_ESCAPE:
                        if getattr(self, 'show_credits',False): 
                            self.show_credits = False
                            self.credits_title_rect.top = WINDOW_CENTER[1]
                            for attr in ('header_counter', 'credits_instances', 'last_created'):
                                if hasattr(self, attr): delattr(self, attr)
                        elif getattr(self, 'quit_prompt', False): 
                            self.quit_prompt = False; self.yes_btn.controller_hovered, self.no_btn.controller_hovered = False, False
                        else: self.requested_state = 'play'

                    if not getattr(self, 'quit_prompt', False):
                        if event.key in (pygame.K_RIGHT, pygame.K_LEFT):
                            self.controller_hover_icon += -1 if event.key == pygame.K_RIGHT else 1
                            for button in self.clickable_icons:
                                if button is self.clickable_icons[self.controller_hover_icon % 3]:
                                    button.controller_hovered = True
                                else: button.controller_hovered = False
                        elif event.key == pygame.K_RETURN:
                            if self.clickable_icons[self.controller_hover_icon % 3].hovered or self.clickable_icons[self.controller_hover_icon % 3].controller_hovered:
                                self.clickable_icons[self.controller_hover_icon % 3].controller_clicked = True
                    else: 
                        if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                            if not self.yes_btn.controller_hovered and not self.no_btn.controller_hovered:
                                self.no_btn.controller_hovered = True
                            else:
                                self.yes_btn.controller_hovered = not self.yes_btn.controller_hovered
                                self.no_btn.controller_hovered = not self.no_btn.controller_hovered
                        elif event.key == pygame.K_RETURN:
                            for button in (self.yes_btn, self.no_btn):
                                if button.hovered or button.controller_hovered:
                                    button.controller_clicked = True
                                    if button.click_sound: button.click_sound.play()

                elif event.type == pygame.JOYBUTTONDOWN:
                    if getattr(self, 'quit_prompt', False):
                        if event.button in (PAD_D_PAD_LEFT, PAD_D_PAD_RIGHT):
                            if not self.yes_btn.controller_hovered and not self.no_btn.controller_hovered:
                                self.no_btn.controller_hovered = True
                                self.yes_btn.controller_hovered = False
                            else:
                                self.yes_btn.controller_hovered = not self.yes_btn.controller_hovered
                                self.no_btn.controller_hovered = not self.no_btn.controller_hovered

                        elif event.button == PAD_A_BUTTON:
                            for button in (self.yes_btn, self.no_btn):
                                if button.hovered or button.controller_hovered:
                                    button.controller_clicked = True
                                    if button.click_sound: button.click_sound.play()

                        elif event.button == PAD_B_BUTTON:
                            self.quit_prompt = False; self.yes_btn.controller_hovered, self.no_btn.controller_hovered = False, False

                        elif event.button in (PAD_START_BUTTON, PAD_SELECT_BUTTON, PAD_HOME_BUTTON):
                            self.quit_prompt = False

                    # --- Normal pause menu controller controls (icons) ---
                    else:
                        if event.button in (PAD_START_BUTTON, PAD_SELECT_BUTTON, PAD_HOME_BUTTON):
                            self.requested_state = 'play'

                        elif event.button in (PAD_D_PAD_LEFT, PAD_D_PAD_RIGHT):
                            self.controller_hover_icon += -1 if event.button == PAD_D_PAD_RIGHT else 1
                            for button in self.clickable_icons:
                                button.controller_hovered = (button is self.clickable_icons[self.controller_hover_icon % 3])

                        elif event.button == PAD_A_BUTTON:
                            if getattr(self, 'show_credits', False):
                                self.show_credits = False
                                pygame.time.set_timer(self.credits_event, 0)
                                self.credits_title_rect.top = WINDOW_CENTER[1]
                                for attr in ('header_counter', 'credits_instances', 'last_created'):
                                    if hasattr(self, attr):
                                        delattr(self, attr)
                            if (self.clickable_icons[self.controller_hover_icon % 3].hovered
                                    or self.clickable_icons[self.controller_hover_icon % 3].controller_hovered):
                                self.clickable_icons[self.controller_hover_icon % 3].controller_clicked = True

                        elif event.button == PAD_B_BUTTON:
                            if getattr(self, 'show_credits', False):
                                self.show_credits = False
                                pygame.time.set_timer(self.credits_event, 0)
                                self.credits_title_rect.top = WINDOW_CENTER[1]
                                for attr in ('header_counter', 'credits_instances', 'last_created'):
                                    if hasattr(self, attr):
                                        delattr(self, attr)
                            else:
                                self.requested_state = 'play'

                    
                if event.type == self.credits_event and getattr(self, 'show_credits', False):
                    if not getattr(self, 'header_counter', False): self.header_counter = 1
                    else: self.header_counter += 1
                    if self.header_counter <= len(self.credits_texts):
                        self.credits_instances.append(CreditsText(self.credits_texts[self.header_counter-1],
                                    self.fonts['credits_header'],
                                    (WINDOW_CENTER[0], WINDOW_HEIGHT),
                                    COLORS['credits_header'],))
                        self.credits_instances.append(CreditsText("Raphael Glueck",
                                    self.fonts['credits_name'],
                                    (WINDOW_CENTER[0], WINDOW_HEIGHT + 50),
                                    COLORS['credits_name'],))
                    else: 
                        if not getattr(self, 'last_created', False): 
                            self.credits_instances.append(CreditsText("Thanks for playing!",
                                        self.fonts['credits_header'],
                                        (WINDOW_CENTER[0], WINDOW_HEIGHT),
                                        COLORS['title_text'],))
                            self.last_created = True

            # --- game over state ---
            elif self.state == 'game_over':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        save_game(self)
                        self.requested_state = 'start'
                    elif event.key == pygame.K_ESCAPE:
                        save_game(self)
                        close_game()
                    elif event.key == pygame.K_1:
                        if getattr(self, 'show_dead_player', False):
                            self.show_dead_player = False
                        else: self.show_dead_player = True
                    elif event.key == pygame.K_2:
                        if getattr(self, 'show_dead_player', False):
                            self.show_fireball = True 
                    elif event.key == pygame.K_3:
                        self.show_apple = True
                    elif event.key == pygame.K_4:
                        self.show_chili = True
                    elif event.key == pygame.K_5:
                        self.show_rectangle = True
                    elif event.key == pygame.K_6:
                        kill_sprites(self.secret_fruits, space=self.menu_space)
                    else:
                        if event.key != KEY_BINDINGS['fullscreen']:
                            self.show_game_over_hint = True
                
                elif event.type == pygame.JOYBUTTONDOWN:
                    if event.button in (PAD_START_BUTTON, PAD_SELECT_BUTTON):
                        save_game(self)
                        self.requested_state = 'start'
                    elif event.button == PAD_HOME_BUTTON:
                        save_game(self)
                        close_game()
                    else: self.show_game_over_hint = True

            # --- settings state ---
            elif self.state == 'settings':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and not self.waiting_for_key:
                        if self.active_settings_tab:
                            self.active_settings_tab = None
                            self.controller_hover_control_text = len(self.control_texts)
                        else:
                            self.requested_state = self.prev_state
                            save_settings(self)

                    if self.waiting_for_key:
                        # assign new key to the selected action
                        if event.key != pygame.K_ESCAPE:
                            KEY_BINDINGS[self.waiting_for_key] = event.key
                        self.waiting_for_key = None
                        pygame.event.clear()
                        # rebuild control texts
                        self.control_texts.clear()

                        # re-add reset button first
                        self.control_texts.append(ClickableText("Reset to Defaults",
                                                                self.fonts["settings_texts"],
                                                                (WINDOW_CENTER[0], 110),
                                                                COLORS['clickable_text_buttons'],
                                                                COLORS['clickable_text_buttons_hovered'],
                                                                self.menu_select_sound,
                                                                self.menu_hover_sound))

                        # rebuild keybind buttons below it
                        y = 180
                        for action, key in KEY_BINDINGS.items():
                            label = f"{action.replace('_', ' ').title()}: {pygame.key.name(key).upper()}"
                            self.control_texts.append(ClickableText(label,
                                                                    self.fonts['settings_texts'],
                                                                    (WINDOW_CENTER[0], y),
                                                                    COLORS['clickable_text_buttons'],
                                                                    COLORS['clickable_text_buttons_hovered'],
                                                                    self.menu_select_sound,
                                                                    self.menu_hover_sound))
                            y += 40

                    # ----- SETTINGS NAV (KEYBOARD) -----
                    if not self.active_settings_tab:
                        if event.key in (pygame.K_UP, pygame.K_DOWN):
                            self.controller_hover_main_settings_text += -1 if event.key == pygame.K_UP else 1
                            for i, button in enumerate(self.main_settings_buttons):
                                button.controller_hovered = (i == (self.controller_hover_main_settings_text % 3))

                        elif event.key == pygame.K_RETURN:
                            idx = self.controller_hover_main_settings_text % 3
                            self.main_settings_buttons[idx].controller_clicked = True
                            if self.main_settings_buttons[idx].click_sound: 
                                self.main_settings_buttons[idx].click_sound.play() # type: ignore

                    elif self.active_settings_tab == 'controls':
                        if event.key in (pygame.K_UP, pygame.K_DOWN):
                            self.controller_hover_control_text += -1 if event.key == pygame.K_UP else 1
                            total_with_back = len(self.control_texts) + 1
                            hover_index = self.controller_hover_control_text % total_with_back

                            # reset hovers
                            for b in self.control_texts:
                                b.controller_hovered = False
                            self.back_btn.controller_hovered = False

                            if hover_index < len(self.control_texts):
                                self.control_texts[hover_index].controller_hovered = True
                            else:
                                self.back_btn.controller_hovered = True

                        elif event.key == pygame.K_RETURN:
                            # click hovered control item OR back
                            for b in self.control_texts:
                                if b.controller_hovered:
                                    b.controller_clicked = True
                                    if b.click_sound:
                                        b.click_sound.play()
                            if self.back_btn.controller_hovered:
                                self.back_btn.controller_clicked = True
                                if self.back_btn.click_sound:
                                    self.back_btn.click_sound.play()

                    elif self.active_settings_tab == 'audio':
                        # audio navigation: row/col + back row
                        max_row = len(self.audio_texts)  # last "row" is Back

                        if event.key in (pygame.K_UP, pygame.K_DOWN):
                            self.audio_nav_row += -1 if event.key == pygame.K_UP else 1
                            self.audio_nav_row %= (max_row + 1)  # include Back

                        elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                            # only switch minus/plus when not on Back row
                            if self.audio_nav_row != max_row:
                                self.audio_nav_col = 0 if event.key == pygame.K_LEFT else 1

                        elif event.key == pygame.K_RETURN:
                            if self.audio_nav_row == max_row:
                                self.back_btn.controller_clicked = True
                                if self.back_btn.click_sound:
                                    self.back_btn.click_sound.play()
                            else:
                                entry = self.audio_texts[self.audio_nav_row]
                                btn = entry["minus"] if self.audio_nav_col == 0 else entry["plus"]
                                btn.controller_clicked = True
                                if btn.click_sound:
                                    btn.click_sound.play()

                        # apply hover visuals after any relevant key
                        for entry_i, entry in enumerate(self.audio_texts):
                            entry["minus"].controller_hovered = False
                            entry["plus"].controller_hovered = False
                            if entry_i == self.audio_nav_row:
                                if self.audio_nav_col == 0:
                                    entry["minus"].controller_hovered = True
                                else:
                                    entry["plus"].controller_hovered = True

                        self.back_btn.controller_hovered = (self.audio_nav_row == max_row)
                elif event.type == pygame.JOYBUTTONDOWN:
                    # Map D-PAD to the same logic as arrow keys
                    if event.button == PAD_D_PAD_UP:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
                    elif event.button == PAD_D_PAD_DOWN:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
                    elif event.button == PAD_D_PAD_LEFT:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
                    elif event.button == PAD_D_PAD_RIGHT:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
                    elif event.button == PAD_A_BUTTON:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
                    elif event.button == PAD_B_BUTTON:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    def set_game_mode(self) -> None:
        # check for state change request
        if not self.requested_state or self.requested_state == self.state:
            if getattr(self, 'show_credits', False) and not getattr(self, 'playing_credits', False):
                pygame.mixer.music.play(loops=0)
                self.playing_credits = True
            elif not getattr(self, 'show_credits', False) and getattr(self, 'playing_credits', False):
                self.playing_credits = False
                pygame.mixer.music.stop()
            return
        
        old, new = self.state, self.requested_state
        self.requested_state = None
        self.state = new

        # --- enter actions ---
        if new == 'start':
            if old == 'game_over':
                if self.music_channel: self.music_channel.stop()
                pygame.mixer.music.stop()
                kill_sprites(self.all_sprites, space=self.menu_space)
                self.init_game_state()
                self.init_sprites()
            change_track(self, random_of_selection([track for track in self.tracks.keys() if track not in ('game_over', 'credits')]),   loop=True)

        elif new == 'play':
            if old == 'start':
                change_track(self, self.current_phase, fade_out=MUSIC_FADE_OUT_ON_GAME_START, fade_in=MUSIC_FADE_IN_ON_GAME_START, loop=False)
                kill_sprites(self.all_sprites, exceptions=(self.player, self.player.glow_sprite, self.player.fire_outline_sprite, self.background), space=self.menu_space)
                self.play_start = perf_counter()
                pygame.key.get_pressed()
                clear_input()
            if old == 'stop':
                for button in self.clickable_icons:
                    button.controller_hovered = False
                for button in self.main_settings_buttons:
                    button.controller_hovered = False

                if self.music_channel: self.music_channel.unpause()
                resume_play_time(self)

        elif new == 'stop':
            for button in self.clickable_icons:
                    button.controller_hovered = False
                    button.controller_clicked = False
            for button in self.main_settings_buttons:
                    button.controller_hovered = False
                    button.controller_clicked = False
            self.controller_hover_icon = 1
            self.controller_hover_main_settings_text = 1
            if old != 'settings':
                if self.music_channel: self.music_channel.pause()
                pause_play_time(self)
            
        elif new == 'game_over':
            kill_sprites(self.all_sprites)
            if self.music_channel: self.music_channel.stop()
            self.game_over_sound.play()
            fade_to_black(self, duration=GAME_OVER_FADE_DURATION)
            clear_input()
            change_track(self, 'game_over', loop=True)
            self.text_surfaces['game_over_score'] = self.fonts['game_over_score'].render(f"Score: {STATS['score']}", True, COLORS['game_over_text'])
            self.text_rects['game_over_score'] = self.text_surfaces['game_over_score'].get_rect(topleft=(10, 10))
            
        elif new == 'settings':
            self.controller_hover_control_text = len(self.control_texts)
            self.prev_state = old

    def start_screen(self, dt: float) -> None:
        self.menu_space.step(dt)
        self.screen.fill(COLORS['start_screen_bg'])
        scaled_pos = get_scaled_mouse_pos(self)

        # --- hover sound ---
        hovered_now = self.text_rects['title'].collidepoint(scaled_pos)
        if hovered_now and not getattr(self, 'hover_sound_played', False):
            self.menu_hover_sound.play()
            self.hover_sound_played = True
        elif not hovered_now:
            self.hover_sound_played = False
        self.hovered = hovered_now

        # --- regular flicker animation ---
        flicker = MAX_FLICKER_INT + (MAX_FLICKER_INT - MIN_FLICKER_INT) * sin(perf_counter() * TITLE_FLICKER_SPEED)
        base_surface = self.text_surfaces['title']
        scaled = pygame.transform.rotozoom(base_surface, 0, 1.1) if self.hovered else base_surface
        scaled.set_alpha(int(flicker))
        rect = scaled.get_rect(center=self.text_rects['title'].center)
        self.screen.blit(scaled, rect)
        self.start_secrets(dt)

    def start_secrets(self, dt: float) -> None: 
        if getattr(self, 'show_start_hint', False):
            self.screen.blit(self.text_surfaces['start_hint'], self.text_rects['start_hint'])

        if getattr(self, 'show_start_player', False):
            # --- initialize ---
            if not hasattr(self, 'start_player_pos'):
                self.start_player_pos = pygame.Vector2(random_of_spectrum(100,WINDOW_WIDTH-100),random_of_spectrum(100,WINDOW_HEIGHT-100))
                self.start_player_vel = pygame.Vector2(230, -230)
                self.start_player_facing_right = True

            # --- move ---
            self.start_player_pos += self.start_player_vel * dt

            # --- get rect from current position ---
            w, h = self.player_sprite_variants[2].get_size()
            rect = pygame.Rect(0, 0, w, h)
            rect.center = self.start_player_pos

            # --- bounce and clamp horizontally ---
            if rect.left <= 0 or rect.right >= WINDOW_WIDTH:
                self.start_player_vel.x *= -1
                self.start_player_facing_right = not self.start_player_facing_right
            if rect.top <= 0 or rect.bottom >= WINDOW_HEIGHT:
                self.start_player_vel.y *= -1

            rect.clamp_ip(pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))
            self.start_player_pos = pygame.Vector2(rect.center)

            # --- adjust facing ---
            img = self.player_sprite_variants[2].copy()
            if not self.start_player_facing_right:
                img = pygame.transform.flip(img, True, False)

            # --- use ability ---
            if self.start_ability:
                progress = (perf_counter() - self.start_ability_time) / self.start_ability_duration
                progress = max(0.0, min(progress, 1.0))
                darkness = 255 - int(255 * min(progress * PLAYER_BLACK_FADE_SPEED, 1))
                overlay = pygame.Surface(self.player_sprite_variants[2].get_size(), pygame.SRCALPHA)
                overlay.fill((darkness, darkness, darkness))
                img.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                if perf_counter() - self.start_ability_time > self.start_ability_duration:
                    self.start_ability = False

            # --- draw ---
            rect = img.get_rect(center=self.start_player_pos)
            self.screen.blit(img, rect)

        if getattr(self, 'show_blueberry', False):
            StartBlueberry(self,
                          (self.all_sprites, self.secret_fruits),
                          'top',
                          self.menu_space,
                          pos=(random_of_spectrum(30,1250), -25))
            self.show_blueberry = False

        if getattr(self, 'show_icicle', False):
            StartIcicle(self,
                   self.LAYERS['obstacles'],
                   (self.all_sprites, self.secret_obstacles),
                   self.icicle_image,
                   self.menu_space,
                   (random_of_spectrum(50,1230), -60))
            self.show_icicle = False

        if getattr(self, 'secret_fruits', False):
            self.secret_fruits.update(dt)
            self.secret_fruits.draw(self.screen)
            if getattr(self, 'show_start_player', False):
                for fruit in self.secret_fruits.sprites():
                    offset = (fruit.rect.x - rect.x, fruit.rect.y - rect.y)
                    if pygame.mask.from_surface(img).overlap(pygame.mask.from_surface(fruit.image), offset):
                        self.menu_space.remove(fruit.body, fruit.shape)
                        fruit.kill()
                        self.eat_fruit_sound.play()

        if getattr(self, 'secret_obstacles', False):
            self.secret_obstacles.update(dt)
            self.secret_obstacles.draw(self.screen)
            if getattr(self, 'show_start_player', False) and not self.start_ability:
                for obstacle in self.secret_obstacles.sprites():
                    offset = (obstacle.rect.x - rect.x, obstacle.rect.y - rect.y)
                    if pygame.mask.from_surface(img).overlap(pygame.mask.from_surface(obstacle.image), offset):
                        self.menu_space.remove(obstacle.body, obstacle.shape)
                        obstacle.kill()
                        self.damage_sound.play()

    def play_loop(self, dt: float) -> None:
        # update dt
        # handle_events
        # set_game_mode
        update_play_time(self)
        self.set_phase(dt)
        self.all_sprites.update(dt)
        self.collisions()
        self.check_record()
        self.all_sprites.draw(self.screen)
        self.draw_lightning_effect()
        self.draw_shadow_guardian_health_bar()
        self.draw_rotten_shadow_health_bar()
        self.draw_hearts()
        self.draw_score_text(COLORS[f'score_{self.current_phase}_phase'], COLORS[f'score_shadow_{self.current_phase}_phase'])
        # present_frame

    def pause_menu(self, dt: float) -> None:
        if not getattr(self, 'show_credits', False):
            mouse_pos = get_scaled_mouse_pos(self)
            mouse_click = pygame.mouse.get_pressed()[0]
            self.all_sprites.draw(self.screen)
            self.draw_shadow_guardian_health_bar()
            self.draw_rotten_shadow_health_bar()

            # --- dim effect ---
            dim = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert_alpha()
            dim.fill((0, 0, 0, 140))
            self.screen.blit(dim, (0, 0))

            if not getattr(self, 'quit_prompt', False):
                # --- display main pause menu ---
                self.draw_hearts()
                self.draw_score_text(COLORS[f'score_{self.current_phase}_phase'], COLORS[f'score_shadow_{self.current_phase}_phase'])
                self.credits_btn.update(mouse_pos, mouse_click)
                self.credits_btn.draw(self.screen)
                if self.credits_btn.clicked:
                    self.show_credits = True
                    pygame.time.set_timer(self.credits_event, 5000)
                    for button in self.clickable_icons:
                        button.controller_hovered = False
                for btn in self.clickable_icons:
                    btn.update(mouse_pos, mouse_click)
                    if btn.hovered or btn.controller_hovered:
                        if btn is self.clickable_icons[0]:
                            self.screen.blit(self.text_surfaces['quit_icon_text'], self.text_rects['quit_icon_text'])
                            for i in range(1,3):
                                self.clickable_icons[i].controller_hovered = False
                        elif btn is self.clickable_icons[1]:
                            self.screen.blit(self.text_surfaces['play_icon_text'], self.text_rects['play_icon_text'])
                            for i in range(0,3,2):
                                self.clickable_icons[i].controller_hovered = False
                        elif btn is self.clickable_icons[2]:
                            self.screen.blit(self.text_surfaces['settings_icon_text'], self.text_rects['settings_icon_text'])
                            for i in range(0,2):
                                self.clickable_icons[i].controller_hovered = False
                        if btn.hover_changed:
                            self.menu_hover_sound.play()
                    btn.draw(self.screen)

                    if btn.clicked or btn.controller_clicked:
                        btn.controller_clicked = False
                        if btn is self.clickable_icons[0]:
                            self.menu_select_sound.play()
                            self.quit_prompt = True
                        elif btn is self.clickable_icons[1]:
                            self.menu_select_sound.play()
                            self.requested_state = 'play'
                        elif btn is self.clickable_icons[2]:
                            self.menu_select_sound.play()
                            self.requested_state = 'settings'
            else:
                # --- display quit prompt ---
                self.screen.blit(self.quit_prompt_surface, self.quit_prompt_rect)
                self.quit_prompt_surface.blit(self.text_surfaces['quit_prompt_heading'], self.text_rects['quit_prompt_heading'])

                for btn in (self.yes_btn, self.no_btn):
                    btn.update(mouse_pos, mouse_click)
                    if btn.hovered:
                        if btn is self.yes_btn:
                            self.no_btn.controller_hovered = False
                        else: self.yes_btn.controller_hovered = False
                    btn.draw(self.screen)

                if self.yes_btn.clicked or self.yes_btn.controller_clicked:   
                    self.yes_btn.controller_clicked = False
                    fade_to_black(self)
                    close_game()
                elif self.no_btn.clicked or self.no_btn.controller_clicked:
                    self.no_btn.controller_clicked = False
                    self.quit_prompt = False
        
        else:
            # --- display credits ---
            if not hasattr(self, 'credits_instances'): self.credits_instances = []
            self.screen.fill(COLORS['credits_bg'])
            if self.credits_title_rect.bottom > 0:
                self.screen.blit(self.credits_title_surf, self.credits_title_rect)
                self.credits_title_rect.bottom -= 60 * dt

            for instance in self.credits_instances:
                if instance.rect.bottom > 0:
                    if instance.text == "Thanks for playing!" and instance.rect.centery <= WINDOW_CENTER[1]:
                        instance.rect.center = WINDOW_CENTER
                        self.screen.blit(self.text_surfaces['credits_hint'], self.text_rects['credits_hint'])
                    else:
                        instance.update(dt)
                    instance.draw(self.screen)

    def game_over_screen(self, dt: float) -> None:
        self.menu_space.step(dt)
        self.screen.fill('black')
        self.screen.blit(self.text_surfaces['game_over'], self.text_rects['game_over'])
        self.game_over_secrets(dt)
        
    def game_over_secrets(self, dt: float) -> None:
        if getattr(self, 'show_game_over_hint', False):
            self.screen.blit(self.text_surfaces['game_over_hint'], self.text_rects['game_over_hint']) 
            self.screen.blit(self.text_surfaces['game_over_score'], self.text_rects['game_over_score'])

        if getattr(self, 'show_dead_player', False):
            self.dead_angle_deg = sin(self.runtime) * 360
            self.dead_player_rotated = pygame.transform.rotozoom(self.player.image, self.dead_angle_deg, 1)
            self.dead_player_rect = self.dead_player_rotated.get_rect(center=self.player.rect.center)
            self.dead_player_mask = pygame.mask.from_surface(self.dead_player_rotated)
            self.screen.blit(self.dead_player_rotated, self.dead_player_rect)

        if getattr(self, 'show_fireball', False):
            angle_deg = getattr(self, 'dead_angle_deg', 0.0)
            angle_rad = radians(angle_deg)
            Fireball(self,
                     self.LAYERS['player_fireballs'],
                     (self.all_sprites, self.secret_fireballs),
                     self.fireball_images,
                     pygame.Vector2(cos(angle_rad), -sin(angle_rad)) * (-1 if not self.player.facing_right else 1),
                     origin=self.dead_player_rect.center)
            self.show_fireball = False
            
        if getattr(self, 'show_apple', False):
            GameOverApple(self,
                          (self.all_sprites, self.secret_fruits),
                          'top',
                          self.menu_space,
                          (random_of_spectrum(20,1260), -25))
            self.show_apple = False

        if getattr(self, 'show_chili', False):
            GameOverChili(self,
                          (self.all_sprites, self.secret_fruits),
                          'top',
                          self.menu_space,
                          (random_of_spectrum(30, 1250), -25))
            self.show_chili = False

        if hasattr(self, 'secret_fireballs') and self.secret_fireballs:
            self.secret_fireballs.update(dt)
            self.secret_fireballs.draw(self.screen)

        if hasattr(self, 'secret_fruits') and self.secret_fruits:
            self.secret_fruits.update(dt)
            self.secret_fruits.draw(self.screen)
            if hasattr(self, 'dead_player_rect') and getattr(self, 'show_dead_player', False):
                for fruit in self.secret_fruits.sprites():
                    offset = (fruit.rect.x - self.dead_player_rect.x, fruit.rect.y - self.dead_player_rect.y)
                    if self.dead_player_mask.overlap(pygame.mask.from_surface(fruit.image), offset):
                        self.menu_space.remove(fruit.body, fruit.shape)
                        fruit.kill()
                        self.eat_fruit_sound.play()

        if getattr(self, 'show_rectangle', False):
            Rectangle(self,
                      self.LAYERS['obstacles'],
                      (self.all_sprites, self.secret_obstacles),
                      self.rectangle_sprite_variants[3],
                      int(random_of_spectrum(300, 500)))
            self.show_rectangle = False

        if getattr(self, 'secret_obstacles', False):
            self.secret_obstacles.update(dt)
            self.secret_obstacles.draw(self.screen)
            if hasattr(self, 'dead_player_rect') and getattr(self, 'show_dead_player', False):
                for obstacle in self.secret_obstacles.sprites():
                    offset = (obstacle.rect.x - self.dead_player_rect.x, obstacle.rect.y - self.dead_player_rect.y)
                    if self.dead_player_mask.overlap(pygame.mask.from_surface(obstacle.image), offset):
                        obstacle.kill()
                        self.damage_sound.play()
            if getattr(self, 'secret_fireballs', False):
                for obstacle in self.secret_obstacles.sprites():
                    if pygame.sprite.groupcollide(self.secret_obstacles, self.secret_fireballs, True, True, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2))):
                        self.eat_fruit_sound.play()

    def settings_menu(self) -> None:
        self.screen.fill(COLORS['settings_bg'])
        mouse_pos = get_scaled_mouse_pos(self)
        mouse_click = pygame.mouse.get_just_pressed()[0]

        if not self.active_settings_tab:
            self.screen.blit(self.text_surfaces['settings'], self.text_rects['settings'])
            for text_btn in self.main_settings_buttons:
                text_btn.update(mouse_pos, mouse_click)

                # mouse hover overrides controller hover: if mouse is on one option,
                # release controller hover from the other main options
                if text_btn.hovered:
                    for other in self.main_settings_buttons:
                        if other is not text_btn:
                            other.controller_hovered = False

                    # keep your controller index consistent with the hovered button
                    self.controller_hover_main_settings_text = self.main_settings_buttons.index(text_btn)

                text_btn.draw(self.screen)

            if self.main_settings_buttons[0].clicked or self.main_settings_buttons[0].controller_clicked:
                self.main_settings_buttons[0].controller_clicked = False
                self.main_settings_buttons[0].clicked = False
                self.active_settings_tab = "audio"
                pygame.event.clear()
                return

            elif self.main_settings_buttons[1].clicked or self.main_settings_buttons[1].controller_clicked:
                self.main_settings_buttons[1].controller_clicked = False
                self.main_settings_buttons[1].clicked = False
                self.active_settings_tab = "controls"
                pygame.event.clear()
                return

            elif self.main_settings_buttons[2].clicked or self.main_settings_buttons[2].controller_clicked:
                self.main_settings_buttons[2].controller_clicked = False
                self.main_settings_buttons[2].clicked = False
                save_settings(self)
                self.requested_state = self.prev_state
                pygame.event.clear()
                return

        elif self.active_settings_tab:
            for button in self.main_settings_buttons[:2]:
                button.controller_hovered = False
                button.controller_clicked = False

            # back button at bottom
            self.back_btn = self.main_settings_buttons[2]

            # only draw back button if not waiting for key
            if not self.waiting_for_key:
                self.back_btn.update(mouse_pos, mouse_click)
                self.back_btn.draw(self.screen)

            # check back button click (mouse OR controller)
            if self.back_btn.clicked or self.back_btn.controller_clicked:
                self.back_btn.controller_clicked = False
                self.back_btn.clicked = False

                if self.active_settings_tab is not None:
                    # leaving a submenu -> return to main menu and preselect Back
                    self.active_settings_tab = None

                    # IMPORTANT: reset selection so the main-menu "Back" is the active/hovered item
                    self.controller_hover_main_settings_text = 2
                    for i, btn in enumerate(self.main_settings_buttons):
                        btn.controller_hovered = (i == 2)
                        btn.controller_clicked = False
                        btn.clicked = False
                else:
                    save_settings(self)
                    self.requested_state = self.prev_state

                pygame.event.clear()
                return

            # --- controls submenu ---
            if self.active_settings_tab == "controls":
                self.screen.blit(self.text_surfaces['controls'], self.text_rects['controls'])

                for btn in self.control_texts:
                    btn.update(mouse_pos, mouse_click)

                    # mouse hover overrides controller hover: un-hover all others + back
                    if btn.hovered:
                        for other in self.control_texts:
                            if other is not btn:
                                other.controller_hovered = False
                        self.back_btn.controller_hovered = False

                    btn.draw(self.screen)

                    # if mouse is hovering back, release controller hover from all control entries
                    if self.back_btn.hovered:
                        for other in self.control_texts:
                            other.controller_hovered = False

                    # handle clicks
                    if (btn.clicked or btn.controller_clicked) and self.waiting_for_key is None:
                        if btn.text == "Reset to Defaults":
                            # restore defaults
                            KEY_BINDINGS.clear()
                            KEY_BINDINGS.update({'move_left': pygame.K_a,
                                                    'move_right': pygame.K_d,
                                                    'move_up': pygame.K_w,
                                                    'move_down': pygame.K_s,
                                                    'ability': pygame.K_SPACE,
                                                    'dash': pygame.K_RETURN,
                                                    'shoot_up': pygame.K_UP,
                                                    'shoot_down': pygame.K_DOWN,
                                                    'shoot_right': pygame.K_RIGHT,
                                                    'shoot_left': pygame.K_LEFT,
                                                    'fullscreen': pygame.K_F11,})

                            # rebuild control texts
                            self.control_texts.clear()
                            self.control_texts.append(ClickableText("Reset to Defaults",
                                                        self.fonts["settings_texts"],
                                                        (WINDOW_CENTER[0], 110),
                                                        COLORS["clickable_text_buttons"],
                                                        COLORS["clickable_text_buttons_hovered"],
                                                        self.menu_select_sound,
                                                        self.menu_hover_sound))
                            y = 180
                            for action, key in KEY_BINDINGS.items():
                                label = f"{action.replace('_', ' ').title()}: {pygame.key.name(key).upper()}"
                                self.control_texts.append(ClickableText(label,
                                                            self.fonts["settings_texts"],
                                                            (WINDOW_CENTER[0], y),
                                                            COLORS["clickable_text_buttons"],
                                                            COLORS["clickable_text_buttons_hovered"],
                                                            self.menu_select_sound,
                                                            self.menu_hover_sound))
                                y += 40
                            pygame.event.clear()
                        else:
                            # clicked a keybinding line
                            for action, key in KEY_BINDINGS.items():
                                label = f"{action.replace('_', ' ').title()}: {pygame.key.name(key).upper()}"
                                if btn.text == label:
                                    self.waiting_for_key = action
                                    pygame.event.clear()

                if self.waiting_for_key:
                    # highlight selected button
                    for btn in self.control_texts:
                        if btn.text.startswith(self.waiting_for_key.replace('_', ' ').title()):
                            btn.color = COLORS['key_binding_prompt']; btn.hover_color = COLORS['key_binding_prompt']; btn.hovered = True
                    prompt = self.fonts['settings_texts'].render("Press new key...", True, COLORS['key_binding_prompt'])
                    rect = prompt.get_rect(center=(WINDOW_CENTER[0], WINDOW_HEIGHT - 60))
                    self.screen.blit(prompt, rect)

            # --- audio submenu ---
            elif self.active_settings_tab == "audio":
                self.screen.blit(self.text_surfaces["audio"], self.text_rects["audio"])
                mouse_pos = get_scaled_mouse_pos(self)
                mouse_click = pygame.mouse.get_just_pressed()[0]

                volumes = {"Master": settings.MASTER_VOLUME, "Music": settings.MUSIC_VOLUME, "SFX": settings.SFX_VOLUME}

                for entry in self.audio_texts:
                    label = entry["label"]

                    # draw label
                    self.screen.blit(entry["text"], entry["rect"])

                    # draw percentage text
                    percent = int(volumes[label] * 100)
                    percent_surface = self.fonts['settings_texts'].render(f"{percent}%", True, COLORS['clickable_text_buttons'])
                    percent_rect = percent_surface.get_rect(center=(WINDOW_CENTER[0], entry["rect"].centery))
                    self.screen.blit(percent_surface, percent_rect)

                    # update buttons
                    entry["minus"].update(mouse_pos, mouse_click)
                    entry["plus"].update(mouse_pos, mouse_click)

                    if entry["minus"].hovered:
                        entry["plus"].controller_hovered = False

                    if entry["plus"].hovered:
                        entry["minus"].controller_hovered = False

                    if entry["minus"].hovered or entry["plus"].hovered:
                        for other in self.audio_texts:
                            if other is not entry:
                                other["minus"].controller_hovered = False
                                other["plus"].controller_hovered = False
                        self.back_btn.controller_hovered = False

                    # draw buttons
                    entry["minus"].draw(self.screen)
                    entry["plus"].draw(self.screen)

                    if entry["minus"].clicked or entry["minus"].controller_clicked:
                        entry["minus"].controller_clicked = False
                        volumes[label] = round(max(0.0, volumes[label] - 0.05), 2)
                        settings.MASTER_VOLUME, settings.MUSIC_VOLUME, settings.SFX_VOLUME = volumes["Master"], volumes["Music"], volumes["SFX"]
                        self.set_all_volumes()
                        save_settings(self)

                    elif entry["plus"].clicked or entry["plus"].controller_clicked:
                        entry["plus"].controller_clicked = False
                        volumes[label] = round(min(1.0, volumes[label] + 0.05), 2)
                        settings.MASTER_VOLUME, settings.MUSIC_VOLUME, settings.SFX_VOLUME = volumes["Master"], volumes["Music"], volumes["SFX"]
                        self.set_all_volumes()
                        save_settings(self)

                # reassign updated globals
                settings.MASTER_VOLUME, settings.MUSIC_VOLUME, settings.SFX_VOLUME = volumes["Master"], volumes["Music"], volumes["SFX"]

                # if mouse is hovering back, release controller hover from all audio +/- buttons
                if self.back_btn.hovered:
                    for other in self.audio_texts:
                        other["minus"].controller_hovered = False
                        other["plus"].controller_hovered = False

# --- Initialization steps ---
    def init_paths(self) -> None:
        # --- detect running mode ---
        if getattr(sys, "frozen", False):
            base_dir: str = sys._MEIPASS # type: ignore
            user_dir: str = os.path.expanduser(join("~", "Documents", "ShadowDrift"))
        else:
            base_dir: str = os.path.dirname(os.path.dirname(__file__))
            user_dir: str = join(base_dir, "data")

        # --- create save directory if needed ---
        os.makedirs(user_dir, exist_ok=True)

        # --- asset file paths ---
        self.BASE_DIR = base_dir
        self.USER_DIR = user_dir
        self.IMG_DIR = join(base_dir, "images")
        self.AUDIO_DIR = join(base_dir, "audio")
        self.DATA_DIR = join(base_dir, "data")
        self.FONT_DIR = join(base_dir, "fonts")
        self.SAVE_FILE = join(user_dir, "save.json")
        self.SETTINGS_FILE = join(user_dir, "settings.json")

    def init_pygame(self) -> None:
        try:
            pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=256)
        except:
            print("Audio preinit failed. Using defaults.")
        pygame.init()
        pygame.mixer.set_num_channels(128)
        self.clock: pygame.Clock = pygame.time.Clock()

        # --- initialize controller ---
        pygame.joystick.init()
        self.controller: Optional[pygame.joystick.JoystickType] = None
        if pygame.joystick.get_count() > 0:
            self.controller = pygame.joystick.Joystick(0)
            print(f"Using {self.controller.get_name()}")

    def init_menu_physics(self) -> None:
        self.menu_space: pymunk.Space = pymunk.Space()
        self.menu_space.gravity = (0, MENU_GRAVITY)
        
        # --- menu floor ---
        floor_y = WINDOW_HEIGHT + 10
        self.menu_floor = pymunk.Segment(
            self.menu_space.static_body,
            (0, floor_y),
            (WINDOW_WIDTH, floor_y),
            10)   # thickness of the collision edge
        
        # --- walls ---
        left_wall  = pymunk.Segment(self.menu_space.static_body, (0, 0), (0, WINDOW_HEIGHT), 1)
        right_wall = pymunk.Segment(self.menu_space.static_body, (WINDOW_WIDTH, 0), (WINDOW_WIDTH, WINDOW_HEIGHT), 1)

        self.menu_floor.elasticity = left_wall.elasticity = right_wall.elasticity = 0.3
        self.menu_floor.friction = left_wall.friction = right_wall.friction = 0.7
        self.menu_space.add(self.menu_floor, left_wall, right_wall)

    def init_window(self) -> None:
        # --- open window ---
        self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.screen = pygame.Surface(BASE_RESOLUTION).convert_alpha()
        # --- set caption ---
        pygame.display.set_caption('Shadow Drift')
        # --- set icon ---
        icon = pygame.image.load(join(self.IMG_DIR, 'icon.png')).convert_alpha()
        pygame.display.set_icon(icon)
        
    def load_sounds(self) -> None:
        # --- game music ---
        self.tracks: dict = {'game_over': pygame.mixer.Sound(join(self.AUDIO_DIR, 'game_over_track.ogg')),
                             'credits': pygame.mixer.music.load(join(self.AUDIO_DIR, 'credits_track.ogg')),
                             'rectangle': pygame.mixer.Sound(join(self.AUDIO_DIR, 'rectangle_track.wav')),
                             'arrow': pygame.mixer.Sound(join(self.AUDIO_DIR, 'arrow_track.wav')),
                             'icicle': pygame.mixer.Sound(join(self.AUDIO_DIR, 'icicle_track.wav')),
                             'jellyfish': pygame.mixer.Sound(join(self.AUDIO_DIR, 'jellyfish_track.wav')),
                             'saw_blade': pygame.mixer.Sound(join(self.AUDIO_DIR, 'saw_blade_track.wav')),
                             'rocket': pygame.mixer.Sound(join(self.AUDIO_DIR, 'rocket_track.wav')),
                             'asteroid': pygame.mixer.Sound(join(self.AUDIO_DIR, 'asteroid_track.wav')),
                             'spike_ball': pygame.mixer.Sound(join(self.AUDIO_DIR, 'spike_ball_track.wav')),
                             'spike_block': pygame.mixer.Sound(join(self.AUDIO_DIR, 'spike_block_track.wav')),
                             'poison_cloud': pygame.mixer.Sound(join(self.AUDIO_DIR, 'poison_cloud_track.wav')),
                             'coconut': pygame.mixer.Sound(join(self.AUDIO_DIR, 'coconut_track.wav')),
                             'music_note': pygame.mixer.Sound(join(self.AUDIO_DIR, 'music_note_track.wav')),
                             'shadow_guardian': pygame.mixer.Sound(join(self.AUDIO_DIR, 'shadow_guardian_track.wav')),
                             'rotten_shadow': pygame.mixer.Sound(join(self.AUDIO_DIR, 'rotten_shadow_track.wav'))}

        # --- sound effects ---
        self.using_controller_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'using_controller_sound.wav'))
        self.menu_hover_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'menu_hover_sound.wav'))
        self.menu_select_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'menu_select_sound.wav'))
        self.title_flash_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'title_flash_sound.wav'))
        self.coin_pickup_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'coin_pickup_sound.wav'))
        self.eat_fruit_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'eat_fruit_sound.wav'))
        self.damage_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'damage_sound.wav'))
        self.death_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'death_sound.wav'))
        self.game_over_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'game_over_sound.ogg'))
        self.record_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'new_record_sound.ogg'))
        self.ability_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'ability_sound.wav'))
        self.dash_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'dash_sound.wav'))
        self.phase_switch_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'phase_switch_sound.wav'))
        self.shoot_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'shoot_sound.wav'))
        self.buff_end_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'buff_end_sound.wav'))
        self.shadow_guardian_growl_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'shadow_guardian_growl_sound.wav'))
        self.shadow_guardian_hurt_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'shadow_guardian_hurt_sound.wav'))
        self.energy_ball_shot_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'energy_ball_shot_sound.wav'))
        self.shadow_guardian_death_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'shadow_guardian_death_sound.wav'))
        self.rotten_shadow_growl_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'rotten_shadow_growl_sound.wav'))
        self.rotten_shadow_hurt_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'rotten_shadow_hurt_sound.wav'))
        self.rotten_shadow_death_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'rotten_shadow_death_sound.wav'))
        self.rotten_shadow_defeated_jingle = pygame.mixer.Sound(join(self.AUDIO_DIR, 'rotten_shadow_defeated_jingle.wav'))
        self.thunder_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'thunder_sound.wav'))
        self.laser_charge_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'laser_charge_sound.wav'))
        self.laser_shoot_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'laser_shoot_sound.wav'))
        self.fireball_block_sound = pygame.mixer.Sound(join(self.AUDIO_DIR, 'fireball_block_sound.wav'))

    def set_all_volumes(self) -> None:
        # --- game music ---
        self.tracks['game_over'].set_volume(GAME_OVER_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        pygame.mixer.music.set_volume(CREDITS_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['rectangle'].set_volume(RECTANGLE_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['arrow'].set_volume(ARROW_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['icicle'].set_volume(ICICLE_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['jellyfish'].set_volume(JELLYFISH_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['saw_blade'].set_volume(SAW_BLADE_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['rocket'].set_volume(ROCKET_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['asteroid'].set_volume(ASTEROID_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['spike_ball'].set_volume(SPIKE_BALL_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['spike_block'].set_volume(SPIKE_BLOCK_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['poison_cloud'].set_volume(POISON_CLOUD_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['coconut'].set_volume(COCONUT_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['music_note'].set_volume(MUSIC_NOTE_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['shadow_guardian'].set_volume(SHADOW_GUARDIAN_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.tracks['rotten_shadow'].set_volume(ROTTEN_SHADOW_TRACK_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)
        self.rotten_shadow_defeated_jingle.set_volume(ROTTEN_SHADOW_DEFEATED_JINGLE_VOLUME * settings.MUSIC_VOLUME * settings.MASTER_VOLUME)

        # --- store base volumes ---
        self.base_volumes = {name: track.get_volume() for name, track in self.tracks.items() if name != 'credits'}

        # --- sound effects ---
        self.using_controller_sound.set_volume(USING_CONTROLLER_SOUND_VOLUME)
        self.menu_hover_sound.set_volume(MENU_HOVER_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.menu_select_sound.set_volume(MENU_SELECT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.title_flash_sound.set_volume(TITLE_FLASH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.coin_pickup_sound.set_volume(COIN_PICKUP_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.eat_fruit_sound.set_volume(EAT_FRUIT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.damage_sound.set_volume(DAMAGE_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.death_sound.set_volume(DEATH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.game_over_sound.set_volume(GAME_OVER_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.record_sound.set_volume(RECORD_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.ability_sound.set_volume(ABILITY_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.dash_sound.set_volume(DASH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.phase_switch_sound.set_volume(PHASE_SWITCH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.shoot_sound.set_volume(SHOOT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.shadow_guardian_growl_sound.set_volume(SHADOW_GUARDIAN_GROWL_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.shadow_guardian_hurt_sound.set_volume(SHADOW_GUARDIAN_HURT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.energy_ball_shot_sound.set_volume(ENERGY_BALL_SHOT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.buff_end_sound.set_volume(BUFF_END_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.shadow_guardian_death_sound.set_volume(SHADOW_GUARDIAN_DEATH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.rotten_shadow_growl_sound.set_volume(ROTTEN_SHADOW_GROWL_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.rotten_shadow_hurt_sound.set_volume(ROTTEN_SHADOW_HURT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.rotten_shadow_death_sound.set_volume(ROTTEN_SHADOW_DEATH_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.thunder_sound.set_volume(THUNDER_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.laser_charge_sound.set_volume(LASER_CHARGE_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.laser_shoot_sound.set_volume(LASER_SHOOT_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)
        self.fireball_block_sound.set_volume(FIREBALL_BLOCK_SOUND_VOLUME * settings.SFX_VOLUME * settings.MASTER_VOLUME)

    def load_graphics(self) -> None:
        # --- fonts ---
        self.fonts: dict[str, pygame.font.Font] = {'title': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), TITLE_FONT_SIZE),
                            'stats': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), SCORE_FONT_SIZE),
                            'game_over': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), GAME_OVER_FONT_SIZE),
                            'game_over_score': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), GAME_OVER_SCORE_FONT_SIZE),
                            'game_over_hint': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), GAME_OVER_HINT_FONT_SIZE),
                            'start_hint': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), START_HINT_FONT_SITZE),
                            'credits_hint': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), CREDITS_HINT_FONT_SITZE),
                            'settings_headers': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), SETTINGS_HEADERS_FONT_SIZE),
                            'settings_texts': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), SETTINGS_TEXTS_FONT_SIZE),
                            'quit_prompt_heading': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), QUIT_PROMPT_HEADING_FONT_SIZE),
                            'quit_prompt_options': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), QUIT_PROMPT_OPTIONS_FONT_SIZE),
                            'credits_button': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), CREDITS_BUTTON_FONT_SIZE),
                            'effect_texts': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), FRUIT_PICKUP_MESSAGES_FONT_SIZE),
                            'credits_header': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), CREDITS_HEADER_FONT_SIZE),
                            'credits_name': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), CREDITS_NAME_FONT_SIZE),
                            'quit_icon_text': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), ICON_TEXTS_FONT_SIZE),
                            'play_icon_text': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), ICON_TEXTS_FONT_SIZE),
                            'settings_icon_text': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), ICON_TEXTS_FONT_SIZE),
                            'shadow_guardian_name': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), SHADOW_GUARDIAN_NAME_FONT_SIZE),
                            'rotten_shadow_name': pygame.font.Font(join(self.FONT_DIR, 'slkscr.ttf'), ROTTEN_SHADOW_NAME_FONT_SIZE)}

        # --- pre-render non-clickable static texts ---
        self.text_surfaces: dict[str, pygame.Surface] = {'title': self.fonts['title'].render("Shadow Drift", True, COLORS['title_text']),
                                    'game_over': self.fonts['game_over'].render("Game Over!", True, COLORS['game_over_text']),
                                    'game_over_hint': self.fonts['game_over_hint'].render("Play again: " + ("START" if self.controller else "ENTER") + "\nClose game: " + ("HOME" if self.controller else "ESC"), True, COLORS['game_over_text']),
                                    'start_hint': self.fonts['start_hint'].render("Start game: " + ("START" if self.controller else "RETURN") + "\nClose game: " + ("HOME" if self.controller else "ESC"), True, COLORS['start_hint']),
                                    'credits_hint': self.fonts['credits_hint'].render("Press A or B" if self.controller else "Press ESC or RETURN", True, COLORS['credits_hint']),
                                    'settings': self.fonts['settings_headers'].render("Settings", True, COLORS['settings_headers']),
                                    'controls': self.fonts['settings_headers'].render("Controls", True, COLORS['settings_headers']),
                                    'audio': self.fonts['settings_headers'].render("Audio", True, COLORS['settings_headers']),
                                    'quit_prompt_heading': self.fonts['quit_prompt_heading'].render("Close the game without saving?", True, COLORS['quit_prompt_heading']),
                                    'quit_icon_text': self.fonts['quit_icon_text'].render("Quit", True, COLORS['quit_icon_text']),
                                    'play_icon_text': self.fonts['quit_icon_text'].render("Continue", True, COLORS['play_icon_text']),
                                    'settings_icon_text': self.fonts['quit_icon_text'].render("Settings", True, COLORS['settings_icon_text']),
                                    'shadow_guardian_name': self.fonts['shadow_guardian_name'].render("Shadow Guardian", True, COLORS['shadow_guardian_name']),
                                    'shadow_guardian_name_shadow': self.fonts['shadow_guardian_name'].render("Shadow Guardian", True, COLORS['shadow_guardian_name_shadow']),
                                    'rotten_shadow_name': self.fonts['rotten_shadow_name'].render("Rotten Shadow", True, COLORS['rotten_shadow_name']),
                                    'rotten_shadow_name_shadow': self.fonts['rotten_shadow_name'].render("Rotten Shadow", True, COLORS['rotten_shadow_name_shadow'])}

        # credits title
        self.credits_title_surf = self.text_surfaces['title'].copy()


        # --- define non-clickable texts positions ---
        self.text_rects: dict[str, pygame.Rect] = {'title': self.text_surfaces['title'].get_rect(center=WINDOW_CENTER),
                                 'game_over': self.text_surfaces['game_over'].get_rect(center=WINDOW_CENTER),
                                 'game_over_hint': self.text_surfaces['game_over_hint'].get_rect(bottomleft=(15, WINDOW_HEIGHT- 15)),
                                 'start_hint': self.text_surfaces['start_hint'].get_rect(bottomleft=(15, WINDOW_HEIGHT- 15)),
                                 'credits_hint': self.text_surfaces['credits_hint'].get_rect(bottomleft=(15, WINDOW_HEIGHT- 15)),
                                 'settings': self.text_surfaces['settings'].get_rect(center=(WINDOW_CENTER[0], 50)),
                                 'controls': self.text_surfaces['controls'].get_rect(center=(WINDOW_CENTER[0], 50)),
                                 'audio': self.text_surfaces['audio'].get_rect(center=(WINDOW_CENTER[0], 50)),
                                 'quit_prompt_heading': self.text_surfaces['quit_prompt_heading'].get_rect(center=(QUIT_RECT_WIDTH/2, QUIT_RECT_HEIGHT/8)),
                                 'quit_icon_text': self.text_surfaces['quit_icon_text'].get_rect(center=(WINDOW_WIDTH - 70, 130)),
                                 'play_icon_text': self.text_surfaces['play_icon_text'].get_rect(center=(WINDOW_WIDTH - 170, 130)),
                                 'settings_icon_text': self.text_surfaces['settings_icon_text'].get_rect(center=(WINDOW_WIDTH - 270, 130)),
                                 'shadow_guardian_name': self.text_surfaces['shadow_guardian_name'].get_rect(center=(WINDOW_CENTER[0], WINDOW_HEIGHT - 58 - BOSS_HEALTH_BAR_HEIGHT)),
                                 'shadow_guardian_name_shadow': self.text_surfaces['shadow_guardian_name_shadow'].get_rect(center=(WINDOW_CENTER[0], WINDOW_HEIGHT- 56 - BOSS_HEALTH_BAR_HEIGHT)),
                                 'rotten_shadow_name': self.text_surfaces['rotten_shadow_name'].get_rect(center=(WINDOW_CENTER[0], WINDOW_HEIGHT - 58 - BOSS_HEALTH_BAR_HEIGHT)),
                                 'rotten_shadow_name_shadow': self.text_surfaces['rotten_shadow_name_shadow'].get_rect(center=(WINDOW_CENTER[0], WINDOW_HEIGHT - 56 - BOSS_HEALTH_BAR_HEIGHT))}
        
        # credits title
        self.credits_title_rect = self.text_rects['title'].copy()
        self.credits_title_rect.top = WINDOW_CENTER[1]
        
        # --- define fruit-collect messages ---
        self.FRUIT_PICKUP_TEXTS: dict[type[Fruit],tuple[str,str]] = {Apple: (f"+{APPLE_POINTS} points", 'apple_effect_text'),
                                         Banana: ("+speed", 'banana_effect_text'),
                                         Blueberry: ("health restored", 'blueberry_effect_text'),
                                         Chili: ("fire power", 'chili_effect_text'),
                                         Grapes: ("extra life", 'grapes_effect_text'),
                                         Pear: ("clear obstacles", 'pear_effect_text')}
        
        # --- define credits texts ---
        self.credits_texts: tuple[str, ...] = ("Director",
                              "Producer",
                              "Designer",
                              "Pixel Artist",
                              "Concept Artist",
                              "Music Supervisor",
                              "Music Composer",
                              "SFX Artist",
                              "Programmer",
                              "2D Animator",
                              "Project Manager",
                              "Production Coordinator",
                              "Creative Director",
                              "Writer",
                              "Editor",
                              "Playtester")
        
        # --- images ---
        self.using_controller_image = pygame.image.load(join(self.IMG_DIR, 'using_controller.png')).convert_alpha()

        self.clickable_icons: list[ClickableIcon] = [ClickableIcon(pygame.image.load(join(self.IMG_DIR, "quit_button.png")).convert_alpha(),(WINDOW_WIDTH - 70, 70)),
                                      ClickableIcon(pygame.image.load(join(self.IMG_DIR, "resume_button.png")).convert_alpha(),(WINDOW_WIDTH - 170, 70)),
                                      ClickableIcon(pygame.image.load(join(self.IMG_DIR, "cog_wheel.png")).convert_alpha(),(WINDOW_WIDTH - 270, 70))]

        self.main_settings_buttons: list[ClickableText] = [ClickableText("Audio", self.fonts['settings_texts'], (WINDOW_CENTER[0], 300), COLORS ['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'], self.menu_select_sound, self.menu_hover_sound),
                                      ClickableText("Controls", self.fonts['settings_texts'], (WINDOW_CENTER[0], 380), COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'], self.menu_select_sound, self.menu_hover_sound),
                                      ClickableText("Back", self.fonts['settings_texts'], (WINDOW_CENTER[0], WINDOW_HEIGHT - 60), COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'], self.menu_select_sound, self.menu_hover_sound),]
        
        # --- quit prompt ---
        # surface
        self.quit_prompt_surface = pygame.Surface((QUIT_RECT_WIDTH + 2*QUIT_RECT_OUTLINE_THICKNESS, QUIT_RECT_HEIGHT + 2*QUIT_RECT_OUTLINE_THICKNESS), pygame.SRCALPHA)
        # rect outline
        pygame.draw.rect(self.quit_prompt_surface, COLORS['quit_prompt_rect_outline'], pygame.Rect(0,0,QUIT_RECT_WIDTH + 2*QUIT_RECT_OUTLINE_THICKNESS,QUIT_RECT_HEIGHT + 2*QUIT_RECT_OUTLINE_THICKNESS), border_radius=QUIT_RECT_ROUNDING + QUIT_RECT_OUTLINE_THICKNESS)
        # rect
        pygame.draw.rect(self.quit_prompt_surface, COLORS['quit_prompt_rect'], pygame.Rect(QUIT_RECT_OUTLINE_THICKNESS,QUIT_RECT_OUTLINE_THICKNESS,QUIT_RECT_WIDTH,QUIT_RECT_HEIGHT),border_radius=QUIT_RECT_ROUNDING)
        self.quit_prompt_rect = self.quit_prompt_surface.get_rect(center=WINDOW_CENTER)
        # clickable texts (yes/no)
        cx, cy = self.quit_prompt_rect.center
        y = cy + 15
        self.yes_btn = ClickableText("Yes", 
                                     self.fonts['quit_prompt_options'],
                                     (cx - 120, y),
                                     COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'],
                                     self.menu_select_sound, self.menu_hover_sound)
        self.no_btn = ClickableText("No", self.fonts["quit_prompt_options"],
                                    (cx + 120, y),
                                    COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'],
                                    self.menu_select_sound, self.menu_hover_sound)
        
        # --- credits clickable text ---
        self.credits_btn = ClickableText("Credits", 
                                         self.fonts['credits_button'],
                                         (80, WINDOW_HEIGHT - 30),
                                         COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'],
                                         self.menu_select_sound, self.menu_hover_sound)
        
        # --- keybinding clickable texts ---
        if not hasattr(self, "control_texts"):
            self.control_texts = [ClickableText('Reset to Defaults', self.fonts['settings_texts'], (WINDOW_CENTER[0], 110), COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'], self.menu_select_sound, self.menu_hover_sound)]
            y = 180
            for action, key in KEY_BINDINGS.items():
                label = f"{action.replace('_', ' ').title()}: {pygame.key.name(key).upper()}"
                btn = ClickableText(
                    label,
                    self.fonts['settings_texts'],
                    (WINDOW_CENTER[0], y),
                    COLORS['clickable_text_buttons'],
                    COLORS['clickable_text_buttons_hovered'],
                    self.menu_select_sound,
                    self.menu_hover_sound)
                self.control_texts.append(btn)
                y += 40

        # --- audio clickable texts ---
        self.audio_texts = []
        labels = [("Master", 300), ("Music", 360), ("SFX", 420)]
        for label, y in labels:
            text_surface = self.fonts["settings_texts"].render(label, True, COLORS['clickable_text_buttons'])
            text_rect = text_surface.get_rect(midleft=(WINDOW_CENTER[0] - 250, y))

            minus_btn = ClickableText("-", self.fonts["settings_texts"],
                                    (WINDOW_CENTER[0] + 90, y),
                                    COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'],
                                    self.menu_select_sound, self.menu_hover_sound)
            plus_btn = ClickableText("+", self.fonts["settings_texts"],
                                    (WINDOW_CENTER[0] + 140, y),
                                    COLORS['clickable_text_buttons'], COLORS['clickable_text_buttons_hovered'],
                                    self.menu_select_sound, self.menu_hover_sound)
            self.audio_texts.append({"label": label, "text": text_surface, "rect": text_rect,
                                        "minus": minus_btn, "plus": plus_btn})
            
        self.audio_nav_row = 0
        self.audio_nav_col = 0

        # --- animated backgrounds ---
        self.backgrounds: dict[str, list[pygame.Surface]] = {
            'rectangle': [pygame.image.load(join(self.IMG_DIR, 'bg_rectangle_phase', f'bg_rectangle_phase_{i}.png')).convert_alpha() for i in range(12)],
            'arrow': [pygame.image.load(join(self.IMG_DIR, 'bg_arrow_phase', 'bg_arrow_phase.png')).convert_alpha()],
            'icicle': [pygame.image.load(join(self.IMG_DIR, 'bg_icicle_phase', 'bg_icicle_phase.png')).convert_alpha()],
            'jellyfish': [pygame.image.load(join(self.IMG_DIR, 'bg_jellyfish_phase', 'bg_jellyfish_phase.png')).convert_alpha()],
            'saw_blade': [pygame.image.load(join(self.IMG_DIR, 'bg_saw_blade_phase', 'bg_saw_blade_phase.png')).convert_alpha()],
            'rocket': [pygame.image.load(join(self.IMG_DIR, 'bg_rocket_phase', 'bg_rocket_phase.png')).convert_alpha()],
            'asteroid': [pygame.image.load(join(self.IMG_DIR, 'bg_asteroid_phase', 'bg_asteroid_phase.png')).convert_alpha()],
            'spike_ball': [pygame.image.load(join(self.IMG_DIR, 'bg_spike_ball_phase', 'bg_spike_ball_phase.png')).convert_alpha()],
            'spike_block': [pygame.image.load(join(self.IMG_DIR, 'bg_spike_block_phase', 'bg_spike_block_phase.png')).convert_alpha()],
            'poison_cloud': [pygame.image.load(join(self.IMG_DIR, 'bg_poison_cloud_phase', 'bg_poison_cloud_phase.png')).convert_alpha()],
            'coconut': [pygame.image.load(join(self.IMG_DIR, 'bg_coconut_phase', 'bg_coconut_phase.png')).convert_alpha()],
            'music_note': [pygame.image.load(join(self.IMG_DIR, 'bg_music_note_phase', 'bg_music_note_phase.png')).convert_alpha()],
            'shadow_guardian': [pygame.image.load(join(self.IMG_DIR, 'bg_shadow_guardian_phase', 'bg_shadow_guardian_phase.png')).convert_alpha()],
            'rotten_shadow': [pygame.image.load(join(self.IMG_DIR, 'bg_rotten_shadow_phase', 'bg_rotten_shadow_phase.png')).convert_alpha()]}
        
        # --- decoration ---
        self.rain_drop_image = pygame.image.load(join(self.IMG_DIR, 'rain_drop.png')).convert_alpha()
        self.lightning_bolt_image = pygame.image.load(join(self.IMG_DIR, 'lightning_bolt.png')).convert_alpha()

        # --- heart images ---
        self.empty_heart = pygame.image.load(join(self.IMG_DIR, 'empty_heart.png')).convert_alpha()
        self.red_heart = pygame.image.load(join(self.IMG_DIR, 'red_heart.png')).convert_alpha()
        self.blue_heart = pygame.image.load(join(self.IMG_DIR, 'blue_heart.png')).convert_alpha()
        self.purple_heart = pygame.image.load(join(self.IMG_DIR, 'purple_heart.png')).convert_alpha()

        # --- player images ---
        self.player_sprite_variants: dict = {1: pygame.image.load(join(self.IMG_DIR, 'player_1.png')).convert_alpha(),
                                             2: pygame.image.load(join(self.IMG_DIR, 'player_2.png')).convert_alpha(),}
        
        self.player_death_animation_frames: list = [pygame.image.load(join(self.IMG_DIR, 'player_death_animation', f'explosion{i}.png')).convert_alpha() for i in range(17)]

        # --- fireballs2 ---
        self.fireball_images: list[pygame.Surface] = import_image_folder(join(self.IMG_DIR, 'fireball'))
        self.blue_fireball_images: list[pygame.Surface] = import_image_folder(join(self.IMG_DIR, 'blue_fireball'))

        # --- other entities ---
        self.rectangle_sprite_variants: list = [pygame.image.load(join(self.IMG_DIR, f"obstacle_{width}.png")).convert_alpha() for width in (250, 300, 350, 400)]

        self.arrow_image = pygame.image.load(join(self.IMG_DIR, 'arrow.png')).convert_alpha()

        self.icicle_image = pygame.image.load(join(self.IMG_DIR, 'icicle.png')).convert_alpha()

        self.jellyfish_frames = [pygame.image.load(join(self.IMG_DIR, 'jellyfish', f'jellyfish{i}.png')).convert_alpha() for i in range(21)]

        self.saw_blade_image = pygame.image.load(join(self.IMG_DIR, 'saw_blade.png')).convert_alpha()

        self.rocket_image = pygame.image.load(join(self.IMG_DIR, 'rocket.png')).convert_alpha()

        self.asteroid_image = pygame.image.load(join(self.IMG_DIR, 'asteroid.png')).convert_alpha()

        self.spike_ball_image = pygame.image.load(join(self.IMG_DIR, 'spike_ball.png')).convert_alpha()

        self.spike_block_image = pygame.image.load(join(self.IMG_DIR, 'spike_block.png')).convert_alpha()

        self.poison_cloud_image = pygame.image.load(join(self.IMG_DIR, 'poison_cloud.png')).convert_alpha()

        self.coconut_image = pygame.image.load(join(self.IMG_DIR, 'coconut.png')).convert_alpha()
        self.coconut_image.set_colorkey((0,0,0))

        self.music_note_sprite_variants: list = [pygame.image.load(join(self.IMG_DIR, 'quarter_note.png')).convert_alpha(),
                                                 pygame.image.load(join(self.IMG_DIR, 'sixteenth_note.png')).convert_alpha(),
                                                 pygame.image.load(join(self.IMG_DIR, 'eighth_note.png')).convert_alpha(),
                                                 pygame.image.load(join(self.IMG_DIR, 'triplet_note.png')).convert_alpha(),
                                                 pygame.image.load(join(self.IMG_DIR, 'clef.png')).convert_alpha()]

        self.fruit_sprite_variants = {Apple: pygame.image.load(join(self.IMG_DIR, 'apple.png')).convert_alpha(),
                                      Blueberry: pygame.image.load(join(self.IMG_DIR, 'blueberry.png')).convert_alpha(),
                                      Banana: pygame.image.load(join(self.IMG_DIR, 'banana.png')).convert_alpha(),
                                      Chili: pygame.image.load(join(self.IMG_DIR, 'chili.png')).convert_alpha(),
                                      Grapes: pygame.image.load(join(self.IMG_DIR, 'grapes.png')).convert_alpha(),
                                      Pear: pygame.image.load(join(self.IMG_DIR, 'pear.png')).convert_alpha()}
        self.fruit_sprite_variants[StartBlueberry] = self.fruit_sprite_variants[Blueberry]
        self.fruit_sprite_variants[GameOverApple] = self.fruit_sprite_variants[Apple]
        self.fruit_sprite_variants[GameOverChili] = self.fruit_sprite_variants[Chili]

        self.coin_frames = [pygame.image.load(join(self.IMG_DIR, 'coin', f'coin{i}.png')).convert_alpha() for i in range(16)]
        
        self.shadow_guardian_image = pygame.image.load(join(self.IMG_DIR, 'shadow_guardian.png')).convert_alpha()

        self.shadow_guardian_death_animation_frames: list = [pygame.image.load(join(self.IMG_DIR, 'shadow_guardian_death_animation', f'shadow_guardian_death_frame{i}.png')).convert_alpha() for i in range(23)]

        self.rotten_shadow_image = pygame.image.load(join(self.IMG_DIR, 'rotten_shadow.png')).convert_alpha()

        self.rotten_shadow_death_animation_frames: list = [pygame.image.load(join(self.IMG_DIR, 'rotten_shadow_death_animation', f'rotten_shadow_death_frame{i}.png')).convert_alpha() for i in range(25)]

        self.laser_beam_image = pygame.image.load(join(self.IMG_DIR, 'laser_beam.png')).convert_alpha()

        self.dark_energy_ball_image = pygame.image.load(join(self.IMG_DIR, 'dark_energy_ball.png')).convert_alpha()

    def init_game_state(self) -> None:
        # --- Game starting conditions ---
        STATS['score'] = 0
        self.state: Optional[str] = None
        self.requested_state: Optional[str] = 'start'
        self.active_settings_tab: Optional[str] = None
        self.waiting_for_key: Optional[str] = None
        self.score_event = pygame.event.custom_type()
        pygame.time.set_timer(self.score_event, SCORE_UPDATE_TIME)
        self.music_channel: Optional[pygame.mixer.Channel] = None
        self.current_track: Optional[str] = None
        self.fullscreen = True

        # --- starting phase ---
        self.current_phase = 'rectangle'
        self.prev_phase: str = self.current_phase
        self.completed_phases: Set[str] = set()

        # --- spawn timers ---
        self.next_rectangle_spawn_time = RECTANGLE_SPAWN_TIME
        self.next_arrow_spawn_time = ARROW_COLUMN_SPAWN_TIME
        self.next_icicle_spawn_time = ICICLE_SPAWN_TIME
        self.next_jellyfish_spawn_time = JELLYFISH_SPAWN_TIME
        self.next_saw_blade_spawn_time = SAW_BLADE_SPAWN_TIME
        self.next_rocket_spawn_time = ROCKET_SPAWN_TIME
        self.next_asteroid_spawn_time = ASTEROID_SPAWN_TIME
        self.next_spike_ball_spawn_time = SPIKE_BALL_SPAWN_TIME
        self.next_spike_block_spawn_time = SPIKE_BLOCK_SPAWN_TIME
        self.next_poison_cloud_spawn_time = POISON_CLOUD_SPAWN_TIME
        self.next_coconut_spawn_time = COCONUT_SPAWN_TIME
        self.next_music_note_spawn_time = MUSIC_NOTE_SPAWN_TIME

        # --- time tracking ---
        if not hasattr(self,'absolute_start_time'):
            self.absolute_start_time: float = perf_counter()
        self.play_time = 0.0
        self.phase_start = 0.0
        self.play_start: Optional[float] = None
        self.pause_start = 0.0
        self.total_paused = 0.0
        self.is_paused = False

        # start player
        self.start_ability_time: float = 0.0
        self.start_ability_duration: float = PLAYER_ABILITY_DURATION
        self.start_ability: bool = False

        for attr in (# reset start secrets
                     'show_start_hint', 'show_icicle', 'show_blueberry', 'show_start_player','start_player_pos','start_player_vel','start_player_facing_right',
                     # reset game over secrets
                     'show_game_over_hint', 'show_rectangle', 'show_chili', 'show_apple','secret_fruits','dead_player_rect','dead_player_mask',
                     # other flags
                     'new_fruit', 'prev_fruit', 'coin_spawn_accum', 'coin_spawn_threshold', 'fruit_spawn_accum', 'fruit_spawn_threshold', 'quit_prompt', 'stats_text', 'stats_text_shadow','prev_stats', 'record_checked', 'phase_ended', 'arrow_sub_phase_start', 'had_shadow_guardian', 'shadow_guardian', 'shadow_guardian_phase_end_start', 'had_rotten_shadow', 'rotten_shadow', 'rotten_shadow_phase_end_start', 'rotten_shadow_jingle_played', 'thunder_sound_played', 'lightning_start', 'lightning_finished', 'last_chili_drop'):
            if hasattr(self, attr):
                delattr(self, attr)

    def init_sprites(self) -> None:
        # --- sprite groups and layers ---
        self.all_sprites = pygame.sprite.LayeredUpdates()
        # actual entities
        self.player_group = pygame.sprite.GroupSingle()
        self.player_fireball_sprites = pygame.sprite.Group()
        self.rotten_shadow_fireball_sprites = pygame.sprite.Group()
        self.coin_sprites = pygame.sprite.Group()
        self.fruit_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.obstacle_sprites = pygame.sprite.Group()
        self.rectangle_sprites = pygame.sprite.Group()
        self.arrow_sprites = pygame.sprite.Group()
        self.icicle_sprites = pygame.sprite.Group()
        self.jellyfish_sprites = pygame.sprite.Group()
        self.saw_blade_sprites = pygame.sprite.Group()
        self.rocket_sprites = pygame.sprite.Group()
        self.asteroid_sprites = pygame.sprite.Group()
        self.spike_ball_sprites = pygame.sprite.Group()
        self.spike_block_sprites = pygame.sprite.Group()
        self.poison_cloud_sprites = pygame.sprite.Group()
        self.coconut_sprites = pygame.sprite.Group()
        self.music_note_sprites = pygame.sprite.Group()
        self.boss_sprites = pygame.sprite.Group()
        self.energy_ball_sprites = pygame.sprite.Group()
        self.boss_obstacle_sprites = pygame.sprite.Group()
        # animations, UI, effects
        self.player_effect_sprites = pygame.sprite.Group()
        self.obstacle_effect_sprites = pygame.sprite.Group()
        self.boss_effect_sprites = pygame.sprite.Group()
        self.UI_text_sprites = pygame.sprite.Group()
        self.background_sprites = pygame.sprite.Group()
        self.particle_sprites = pygame.sprite.Group()
        self.secret_fireballs = pygame.sprite.Group()
        self.secret_fruits = pygame.sprite.Group()
        self.secret_obstacles = pygame.sprite.Group()

        self.LAYERS: dict[str, float] = {'backgrounds': 1,
                       'laser_beam': 1.1,
                       'bosses': 2, 'boss_death_animation': 2.1,
                       'player_banana_trail': 3, 'player': 3.1, 'player_fire_outline': 3.2, 'player_glow': 3.3, 'player_death_animation': 3.4,
                       'coins': 4, 'fruits': 4.1,
                       'player_fireballs': 5,
                       'object_effects': 6, 'obstacles': 6.1,
                       'boss_projectiles': 7,
                       'particles': 8,
                       'ui_texts': 9}

        # --- instantiate background ---
        self.background = AnimatedBackground(self,
                                             (self.all_sprites, self.background_sprites),
                                             self.backgrounds[self.current_phase],
                                             BACKGROUND_SCROLLABILITIES[self.current_phase])

        # --- instantiate player sprite ---
        Player(self, (self.all_sprites, self.player_group))
        self.player: Player | Any = self.player_group.sprite

    def load_save(self) -> None:
        try:
            with open(self.SAVE_FILE) as f:
                save_data = json.load(f)
                STATS['record'] = save_data.get('record',0)
                self.previous_runtime = save_data.get('total_runtime[s]', 0.0)
        except:
            self.previous_runtime = 0.0

    def load_settings(self) -> None:
        try:
            with open(self.SETTINGS_FILE) as f:
                settings_data = json.load(f)

                # controls
                loaded_bindings: dict = settings_data.get('key_bindings', {}) 
                for action, key_name in loaded_bindings.items():
                    try:
                        KEY_BINDINGS[action] = pygame.key.key_code(key_name)
                    except:
                        pass

                # audio volumes
                audio = settings_data.get("audio", {})
                settings.MASTER_VOLUME = audio.get("master", 1.0)
                settings.MUSIC_VOLUME = audio.get("music", 1.0)
                settings.SFX_VOLUME = audio.get("sfx", 1.0)
        except:
            pass

    def create_custome_events(self) -> None:
        # --- credits text spawn rate ---
        self.credits_event = pygame.event.custom_type()
        pygame.time.set_timer(self.credits_event, 5000)

        # --- increase score with time ---
        self.score_event = pygame.event.custom_type()
        pygame.time.set_timer(self.score_event, SCORE_UPDATE_TIME)

    @property
    def runtime(self) -> float:
        """Total runtime since the program started (seconds)."""
        return perf_counter() - self.absolute_start_time

    def display_controller_image(self, dt: float) -> None:
        if not self.controller:
            return
        
        if self.runtime < 4 and self.state == 'start':
            if not getattr(self, 'using_controller_sound_played', False):
                self.using_controller_sound.play()
                self.using_controller_sound_played = True
            self.screen.blit(self.using_controller_image, (WINDOW_WIDTH-self.using_controller_image.get_width()-1, WINDOW_HEIGHT-self.using_controller_image.get_height()-1))

# --- Play loop ---

    def set_phase(self, dt: float) -> None:
        if getattr(self, 'phase_ended', False) and self.player.is_alive:
            self.phase_ended = False
            STATS['score'] += PHASE_END_POINTS[self.current_phase]
            self.phase_switch_sound.play()
            pause_play_time(self)
            fade_to_black(self, duration=PHASE_CHANGE_FADE_DURATION)
            resume_play_time(self)
            clear_input()
            kill_sprites(self.background_sprites)
            kill_sprites(self.enemy_sprites)
            kill_sprites(self.obstacle_sprites)
            kill_sprites(self.boss_sprites)
            kill_sprites(self.coin_sprites)
            kill_sprites(self.fruit_sprites)
            kill_sprites(self.player_fireball_sprites)
            kill_sprites(self.particle_sprites)
            if self.current_phase not in ('rectangle', 'shadow_guardian', 'rotten_shadow'):
                self.completed_phases.add(self.current_phase)
                if len(self.completed_phases) >= len(PHASE_PROBABILITIES.keys()):
                    self.completed_phases.clear()
            if STATS['score'] >= SHADOW_GUARDIAN_PHASE_START_POINTS and not getattr(self, 'had_shadow_guardian', False):
                self.current_phase = 'shadow_guardian'
            elif STATS['score'] >= ROTTEN_SHADOW_PHASE_START_POINTS and not getattr(self, 'had_rotten_shadow', False):
                self.current_phase = 'rotten_shadow'
            else:
                self.prev_phase = self.current_phase
                while self.current_phase == self.prev_phase or self.current_phase in self.completed_phases:
                    self.current_phase = random_of_selection(list(PHASE_PROBABILITIES.keys()), list(PHASE_PROBABILITIES.values()))
            change_track(self, self.current_phase, fade_out=100, fade_in=150, loop=True if self.current_phase in ('shadow_guardian', 'rotten_shadow') else False)
            self.background = AnimatedBackground(self,
                                                 (self.all_sprites, self.background_sprites),
                                                 self.backgrounds[self.current_phase],
                                                 BACKGROUND_SCROLLABILITIES[self.current_phase])
            self.change_score_color = True
            self.phase_start = self.play_time
            if self.current_phase in ('arrow', 'saw_blade'):
                self.player.rect.center = (WINDOW_CENTER[0] + 400, WINDOW_CENTER[1]) 
                self.player.facing_right = False
            elif self.current_phase in ('music_note', 'rotten_shadow'):
                self.player.rect.center = (WINDOW_CENTER[0] - 400, WINDOW_CENTER[1])
                self.player.facing_right = True
            elif self.current_phase in ('rocket', 'jellyfish', 'poison_cloud'):
                self.player.rect.center = (WINDOW_CENTER[0], WINDOW_CENTER[1] - 200)
            elif self.current_phase in ('shadow_guardian', 'icicle', 'coconut'):
                self.player.rect.center = (WINDOW_CENTER[0], WINDOW_CENTER[1] + 200)
            else:
                self.player.rect.center = WINDOW_CENTER
            
        match(self.current_phase):
            case 'rectangle':
                self.rectangle_phase()
                self.spawn_coin(dt, spawn='top', spawn_tendency=0.3)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.3)
            case 'arrow':
                self.arrow_phase()
                self.spawn_coin(dt, spawn='left', spawn_tendency=0.7)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.7)
            case 'icicle':
                self.icicle_phase()
                self.spawn_coin(dt, spawn=random_of_selection(['left', 'right']), spawn_tendency=0.8)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.6)
            case 'jellyfish':
                self.jellyfish_phase()
                self.spawn_coin(dt, spawn=random_of_selection(['left', 'right']), speed_tendency=0.1)
                self.spawn_fruit(dt, spawn='top', speed_tendency=0.1)
            case 'saw_blade':
                self.saw_blade_phase()
                self.spawn_coin(dt, spawn='top', speed_tendency=0.4, spawn_tendency=0.7)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.7)
            case 'rocket':
                self.rocket_phase()
                self.spawn_coin(dt, spawn='bottom', speed_tendency=0.35)
                self.spawn_fruit(dt, spawn='bottom', speed_tendency=0.35, rotation=True)
            case 'asteroid':
                self.asteroid_phase()
                self.spawn_coin(dt, spawn=random_of_selection(['left', 'right', 'top', 'bottom']), speed_tendency=0.25, spawn_tendency=0.5)
                self.spawn_fruit(dt, spawn=random_of_selection(['left', 'right', 'top', 'bottom']), speed_tendency=0.25, spawn_tendency=0.5, rotation=True)
            case 'spike_ball':
                self.spike_ball_phase()
                self.spawn_coin(dt, spawn='top', spawn_tendency=0.5)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.5)
            case 'spike_block':
                self.spike_block_phase()
                self.spawn_coin(dt, spawn=random_of_selection(['left', 'right']))
                self.spawn_fruit(dt, spawn=random_of_selection(['left', 'right']))
            case 'poison_cloud':
                self.poison_cloud_phase()
                self.spawn_coin(dt, spawn=random_of_selection(['right', 'left']), spawn_tendency=0.7, speed_tendency=0.7)
                self.spawn_fruit(dt, spawn=random_of_selection(['right', 'left']), spawn_tendency=0.7, speed_tendency=0.7)
            case 'coconut':
                self.coconut_phase()
                self.spawn_coin(dt, spawn='top', spawn_tendency=0.5, speed_tendency=0.6)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.5, speed_tendency=0.6)
            case 'music_note':
                self.music_note_phase()
                self.spawn_coin(dt, spawn='top', spawn_tendency=0.3)
                self.spawn_fruit(dt, spawn='top', spawn_tendency=0.3)
            case 'shadow_guardian':
                self.shadow_guardian_phase()
                if self.shadow_guardian.current_health > 0:
                    self.spawn_fruit(dt, spawn='top', spawns_per_min=5, speed_tendency=0.3, fruits=(Blueberry, Banana, Grapes))
            case 'rotten_shadow':
                self.rotten_shadow_phase()
                if self.rotten_shadow.current_health > 0:
                    self.spawn_fruit(dt, spawn='top', spawns_per_min=5.5, speed_tendency=0.3, fruits=(Blueberry, Banana, Grapes))

    def rectangle_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=RECTANGLE_SPEEDS, spawn_rate_factors=RECTANGLE_SPAWN_RATE_FACTORS, background_speeds=RECTANGLE_BACKGROUND_SPEEDS)

        # --- spawn rectangle ---
        if self.play_time >= self.next_rectangle_spawn_time:
            Rectangle(self,
                      self.LAYERS['obstacles'],
                      (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.rectangle_sprites),
                      random_of_selection(self.rectangle_sprite_variants, weights=weight),
                      speed)
            self.next_rectangle_spawn_time = self.play_time + RECTANGLE_SPAWN_TIME / spawn_rate_factor

    def arrow_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=ARROW_SPEEDS, spawn_rate_factors=ARROW_SPAWN_RATE_FACTORS, background_speeds=ARROW_BACKGROUND_SPEEDS)

        # --- select sub-phase ---
        if self.play_time - getattr(self, 'arrow_sub_phase_start', -ARROW_SUB_PHASE_DURATION) >= ARROW_SUB_PHASE_DURATION:
            self.prev_arrow_sub_phase = getattr(self, 'arrow_sub_phase', None)
            while self.prev_arrow_sub_phase == getattr(self, 'arrow_sub_phase', None):
                self.arrow_sub_phase = random_of_selection(('columns', 'singles'))
            self.arrow_sub_phase_start = self.play_time

        # --- spawn arrow according to phase ---
        if self.play_time >= self.next_arrow_spawn_time and self.play_time - self.phase_start > ARROW_PHASE_DELAY and self.play_time - self.arrow_sub_phase_start >= 1.0:
            match(self.arrow_sub_phase):
                    case 'columns':
                        height = random_of_selection(ARROW_COLUMN_SPAWN_HEIGHTS)
                        for i in range(0, 480, 40):
                            Arrow(self,
                                  self.LAYERS['obstacles'],
                                  (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.arrow_sprites),
                                  self.arrow_image,
                                  speed,
                                  i + height)
                        self.next_arrow_spawn_time = self.play_time + ARROW_COLUMN_SPAWN_TIME / spawn_rate_factor

                    case 'singles':
                        Arrow(self,
                              self.LAYERS['obstacles'],
                              (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.arrow_sprites),
                              self.arrow_image,
                              speed,
                              random_of_spectrum(0,WINDOW_HEIGHT))
                        self.next_arrow_spawn_time = self.play_time + ARROW_SINGLES_SPAWN_TIME / spawn_rate_factor

    def icicle_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=ICICLE_SPEEDS, spawn_rate_factors=ICICLE_SPAWN_RATE_FACTORS)

        # --- spawn icicle ---
        if self.play_time >= self.next_icicle_spawn_time and self.play_time - self.phase_start > ICICLE_PHASE_DELAY:
            Icicle(self,
                   self.LAYERS['obstacles'],
                   (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.icicle_sprites),
                   self.icicle_image,
                   speed)
            self.next_icicle_spawn_time = self.play_time + ICICLE_SPAWN_TIME / spawn_rate_factor

    def jellyfish_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=JELLYFISH_SPEEDS)

        # --- spawn jellyfish ---
        if self.play_time >= self.next_jellyfish_spawn_time and self.play_time - self.phase_start > JELLYFISH_PHASE_DELAY:
            Jellyfish(self,
                      self.LAYERS['obstacles'],
                      (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.jellyfish_sprites),
                      self.jellyfish_frames,
                      speed)
            self.next_jellyfish_spawn_time = self.play_time + JELLYFISH_SPAWN_TIME

    def saw_blade_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=SAW_BLADE_SPEEDS, rotation_speeds=SAW_BLADE_ROTATION_SPEEDS, spawn_rate_factors=SAW_BLADE_SPAWN_RATE_FACTORS)

        # --- spawn saw blade ---
        if self.play_time >= self.next_saw_blade_spawn_time and self.play_time - self.phase_start > SAW_BLADE_PHASE_DELAY:
            SawBlade(self,
                     self.LAYERS['obstacles'],
                     (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.saw_blade_sprites),
                     self.saw_blade_image,
                     speed,
                     rotation_speed=rotation_speed)
            self.next_saw_blade_spawn_time = self.play_time + SAW_BLADE_SPAWN_TIME / spawn_rate_factor

    def rocket_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=ROCKET_SPEEDS, spawn_rate_factors=ROCKET_SPAWN_RATE_FACTORS)

        # --- spawn rocket ---
        if self.play_time >= self.next_rocket_spawn_time and self.play_time - self.phase_start > ROCKET_PHASE_DELAY:
            Rocket(self,
                   self.LAYERS['obstacles'],
                   (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.rocket_sprites),
                   self.rocket_image,
                   speed)
            self.next_rocket_spawn_time = self.play_time + ROCKET_SPAWN_TIME / spawn_rate_factor

    def asteroid_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=ASTEROID_SPEEDS)

        # --- spawn rocket ---
        if self.play_time >= self.next_asteroid_spawn_time and self.play_time - self.phase_start > ASTEROID_PHASE_DELAY:
            Asteroid(self,
                     self.LAYERS['obstacles'],
                    (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.asteroid_sprites),
                    self.asteroid_image,
                    speed)
            self.next_asteroid_spawn_time = self.play_time + ASTEROID_SPAWN_TIME

    def spike_ball_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=SPIKE_BALL_SPEEDS, rotation_speeds=SPIKE_BALL_ROTATION_SPEEDS)

        # --- spawn spike ball ---
        if self.play_time >= self.next_spike_ball_spawn_time and self.play_time - self.phase_start > SPIKE_BALL_PHASE_DELAY:
            SpikeBall(self,
                      self.LAYERS['obstacles'],
                      (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.spike_ball_sprites),
                      self.spike_ball_image,
                      speed,
                      0,
                      rotation_speed,
                      random_of_selection(('right', 'left')))
            self.next_spike_ball_spawn_time = self.play_time + SPIKE_BALL_SPAWN_TIME

    def spike_block_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=SPIKE_BLOCK_SPEEDS)

        # --- spawn spike block ---
        if self.play_time >= self.next_spike_block_spawn_time and self.play_time - self.phase_start > SPIKE_BLOCK_PHASE_DELAY:
            SpikeBlock(self,
                       self.LAYERS['obstacles'],
                       (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.spike_block_sprites),
                       self.spike_block_image,
                       speed,
                       random_of_selection(('top', 'bottom')))
            self.next_spike_block_spawn_time = self.play_time + SPIKE_BLOCK_SPAWN_TIME

    def poison_cloud_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=POISON_CLOUD_SPEEDS, spawn_rate_factors=POISON_CLOUD_SPAWN_RATE_FACTORS)

        if self.play_time >= self.next_poison_cloud_spawn_time and self.play_time - self.phase_start > POISON_CLOUD_DELAY:
            PoisonCloud(self,
                       self.LAYERS['obstacles'],
                       (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.poison_cloud_sprites),
                       self.poison_cloud_image,
                       speed)
            self.next_poison_cloud_spawn_time = self.play_time + POISON_CLOUD_SPAWN_TIME / spawn_rate_factor

    def coconut_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=COCONUT_SPEEDS, spawn_rate_factors=COCONUT_SPAWN_RATE_FACTORS)

        # --- spawn coconut ---
        if self.play_time >= self.next_coconut_spawn_time and self.play_time - self.phase_start > COCONUT_PHASE_DELAY:
            Coconut(self,
                    self.LAYERS['obstacles'],
                    (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.coconut_sprites),
                    self.coconut_image,
                    speed)
            self.next_coconut_spawn_time = self.play_time + COCONUT_SPAWN_TIME / spawn_rate_factor

    def music_note_phase(self) -> None:
        # --- phase parameters ---
        if self.play_time - self.phase_start >= FOURTH_OBSTACLE_PHASE_END:
            self.phase_ended = True
            return
        speed, rotation_speed, spawn_rate_factor, weight = set_phase_parameters(self, speeds=MUSIC_NOTE_SPEEDS, spawn_rate_factors=MUSIC_NOTE_SPAWN_RATE_FACTORS)
        # --- spawn music note ---
        if self.play_time >= self.next_music_note_spawn_time and self.play_time - self.phase_start > MUSIC_NOTE_PHASE_DELAY:
            MusicNote(self,
                      self.LAYERS['obstacles'],
                      (self.all_sprites, self.enemy_sprites, self.obstacle_sprites, self.music_note_sprites),
                      random_of_selection(self.music_note_sprite_variants),
                      speed)
            self.next_music_note_spawn_time = self.play_time + MUSIC_NOTE_SPAWN_TIME / spawn_rate_factor

    def shadow_guardian_phase(self) -> None:
        if getattr(self, 'init_shadow_guardian_phase_end', False):
            if self.play_time - self.shadow_guardian_phase_end_start > SHADOW_GUARDIAN_PHASE_END_DURATION:
                self.init_shadow_guardian_phase_end = False
                self.had_shadow_guardian = True
                self.phase_ended = True
                if self.music_channel: self.music_channel.fadeout(3000)
            return
        if self.play_time - getattr(self, 'last_chili_drop', -10) > 10:
            Chili(self, (self.all_sprites, self.fruit_sprites), 'top', random_of_spectrum(100,180))
            self.last_chili_drop = self.play_time
        if not getattr(self, 'shadow_guardian', False):
            self.shadow_guardian = ShadowGuardian(self, (self.all_sprites, self.enemy_sprites, self.boss_sprites))
            
        if getattr(self, 'shadow_guardian_defeated', False):
            self.shadow_guardian_defeated = False
            if self.music_channel: self.music_channel.stop()
            self.init_shadow_guardian_phase_end = True
            self.shadow_guardian_phase_end_start = self.play_time
            kill_sprites(self.boss_obstacle_sprites)
            kill_sprites(self.obstacle_sprites)
            return

    def rotten_shadow_phase(self) -> None:
        if not getattr(self, 'rotten_shadow', False):
            self.rotten_shadow = RottenShadow(self, (self.all_sprites, self.enemy_sprites, self.boss_sprites))

        if self.rotten_shadow.enraged:
            if not getattr(self, 'thunder_sound_played', False):
                self.thunder_sound.play()
                self.thunder_sound_played = True
            RainDrop(self, self.LAYERS['particles'], (self.all_sprites, self.particle_sprites), self.rain_drop_image, 700)
            RainDrop(self, self.LAYERS['particles'], (self.all_sprites, self.particle_sprites), self.rain_drop_image, 700)
            RainDrop(self, self.LAYERS['particles'], (self.all_sprites, self.particle_sprites), self.rain_drop_image, 700)

        if getattr(self, 'init_rotten_shadow_phase_end', False):
            if self.play_time - self.rotten_shadow_phase_end_start > 2.2 and not getattr(self, 'rotten_shadow_jingle_played', False):
                self.rotten_shadow_defeated_jingle.play()
                self.rotten_shadow_jingle_played = True
            if self.play_time - self.rotten_shadow_phase_end_start > ROTTEN_SHADOW_PHASE_END_DURATION:
                self.init_rotten_shadow_phase_end = False
                self.had_rotten_shadow = True
                self.phase_ended = True
            return
        
        if self.play_time - getattr(self, 'last_chili_drop', -10) > 8:
            Chili(self, (self.all_sprites, self.fruit_sprites), 'top', random_of_spectrum(100,180))
            self.last_chili_drop = self.play_time
            
        if getattr(self, 'rotten_shadow_defeated', False):
            self.rotten_shadow_defeated = False
            if self.music_channel: self.music_channel.stop()
            self.init_rotten_shadow_phase_end = True
            self.rotten_shadow_phase_end_start = self.play_time
            kill_sprites(self.boss_obstacle_sprites)
            kill_sprites(self.obstacle_sprites)
            return

    def spawn_coin(self, dt: float, spawn: str, spawns_per_min: float = COIN_SPAWNS_PER_MINUTE, spawn_tendency: Optional[float] = None, speed_tendency: Optional[float] = None) -> None:
        if not hasattr(self, "coin_spawn_accum"):
            self.coin_spawn_accum = 0.0
            self.coin_spawn_threshold = random.uniform(COIN_SPAWN_JITTER[0], COIN_SPAWN_JITTER[1])

        self.coin_spawn_accum += (spawns_per_min / 60.0) * dt

        if self.coin_spawn_accum >= self.coin_spawn_threshold:
            self.coin_spawn_accum -= self.coin_spawn_threshold
            self.coin_spawn_threshold = random.uniform(COIN_SPAWN_JITTER[0], COIN_SPAWN_JITTER[1])

            Coin(self,
                (self.all_sprites, self.coin_sprites),
                self.coin_frames,
                spawn=spawn,
                speed=random_of_spectrum(COIN_SPEED_RANGE[0], COIN_SPEED_RANGE[1], bias=speed_tendency),
                spawn_bias=spawn_tendency)

    def spawn_fruit(self, dt: float, spawn: str, spawns_per_min: float = FRUIT_SPAWNS_PER_MINUTE, spawn_tendency: Optional[float] = None, speed_tendency: Optional[float] = None, rotation: bool = False, fruits: tuple[type[Fruit], ...] = (Apple,Blueberry,Banana,Chili,Grapes,Pear)) -> None:
        if not hasattr(self, "fruit_spawn_accum"):
            self.fruit_spawn_accum = 0.0
            self.fruit_spawn_threshold = random.uniform(FRUIT_SPAWN_JITTER[0], FRUIT_SPAWN_JITTER[1])

        self.fruit_spawn_accum += (spawns_per_min / 60.0) * dt

        if self.fruit_spawn_accum >= self.fruit_spawn_threshold:
            self.fruit_spawn_accum -= self.fruit_spawn_threshold
            self.fruit_spawn_threshold = random.uniform(FRUIT_SPAWN_JITTER[0], FRUIT_SPAWN_JITTER[1])

            prev = getattr(self, "prev_fruit", None)

            while True:
                new = random_of_selection(fruits,
                    list(FRUITS_SPAWN_PROBABILITIES[str(fruit.__name__).lower()] for fruit in fruits))
                if new == prev and new is not Apple:
                    continue
                self.new_fruit = new
                break

            self.new_fruit(self,
                (self.all_sprites, self.fruit_sprites),
                speed=random_of_spectrum(FRUIT_SPEED_RANGE[0], FRUIT_SPEED_RANGE[1], bias=speed_tendency),
                spawn=spawn,
                spawn_bias=spawn_tendency,
                rotate=rotation)
            self.prev_fruit = self.new_fruit

    def collisions(self) -> None:
        # --- fireball collisions ---
        shot_obstacles = pygame.sprite.groupcollide(self.obstacle_sprites, self.player_fireball_sprites, False, True, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2)))
        if shot_obstacles:
            for obstacle in shot_obstacles:
                if obstacle not in self.rotten_shadow_fireball_sprites and obstacle not in self.player_fireball_sprites:
                    obstacle.handle_getting_shot()
                else:
                    self.fireball_block_sound.play()
                    obstacle.kill()

        shot_bosses = pygame.sprite.groupcollide(self.boss_sprites, self.player_fireball_sprites, False, True, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2)))
        if shot_bosses:
            for boss in shot_bosses:
                boss.take_damage()

        if not self.player.is_alive:
            return
        # --- enemy collisions ---
        if not self.player.iframes_timer.active and not self.player.ability_lasting_timer.active and not self.player.dash_lasting_timer.active:
            hit_enemy = pygame.sprite.spritecollide(self.player, self.enemy_sprites, False, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2)))
            if hit_enemy:
                for enemy in hit_enemy: 
                    if enemy in self.energy_ball_sprites:
                        self.shadow_guardian.energy_ball = None
                    if enemy in self.obstacle_sprites:
                        enemy.kill()
                if self.player.extra_life:
                    self.player.extra_life -= 1
                else:
                    self.player.health -= 1
                if self.player.health >= 1:
                    self.damage_sound.play()
                    if not self.player.ability_lasting_timer.active:
                        self.player.iframes_timer.activate()
                else:
                    self.player.is_alive = False
                    self.death_sound.play()
                    PlayerDeathAnimation(self, (self.all_sprites, self.player_effect_sprites))
                    self.player.kill()

                    for sprite in list(self.all_sprites):
                        if getattr(sprite, "is_trail", False) or getattr(sprite, "is_effect_text", False):
                            sprite.kill()

        # --- fruit collisions ---
        eaten_fruits = pygame.sprite.spritecollide(self.player, self.fruit_sprites, True, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2)))
        if eaten_fruits:
            for fruit in eaten_fruits:
                last_stats = [STATS['score'], self.player.health, self.player.banana_boost_timer.start_time, self.player.banana_boost_timer.active, self.player.fire_power_lasting_timer.active, self.player.fire_power_lasting_timer.start_time, self.player.extra_life]
                fruit.apply_effect()
                new_stats = [STATS['score'], self.player.health, self.player.banana_boost_timer.start_time, self.player.banana_boost_timer.active, self.player.fire_power_lasting_timer.active, self.player.fire_power_lasting_timer.start_time, self.player.extra_life]
                if new_stats != last_stats:
                    fruit.display_pickup_message(self.fonts['effect_texts'], self.FRUIT_PICKUP_TEXTS)
                self.eat_fruit_sound.play()

        collected_coins = pygame.sprite.spritecollide(self.player, self.coin_sprites, True, lambda s1, s2: bool(pygame.sprite.collide_mask(s1, s2)))
        if collected_coins:
            for coin in collected_coins:
                STATS['score'] += COIN_POINTS
                self.coin_pickup_sound.play()

    def check_record(self) -> None:
        if STATS['score'] > STATS['record'] and not getattr(self, 'record_checked', False):
            self.record_checked = True
            self.record_sound.play()

    def draw_lightning_effect(self) -> None:
        if self.current_phase != 'rotten_shadow':
            return
        
        if self.rotten_shadow.enraged and not getattr(self, 'lightning_finished', False):
            if not hasattr(self, 'lightning_start'):
                self.lightning_start = self.play_time
            flash_intensity: int = int(100 + 155 * abs(sin(perf_counter() * ROTTEN_SHADOW_ENRAGE_FLASH_SPEED)))
            flash_overlay: pygame.Surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT)).convert_alpha()
            flash_overlay.fill(pygame.Color(flash_intensity, flash_intensity, flash_intensity, 80))
            self.screen.blit(flash_overlay, (0, 0))
        # end it after a few sec
        if getattr(self, 'lightning_start', None):
            if self.play_time - self.lightning_start > LIGHTNING_DURATION:
                self.lightning_finished = True
            if random.random() < LIGHTNING_BOLT_CHANCE_PER_FRAME:
                self.screen.blit(self.lightning_bolt_image, (random_of_spectrum(0, WINDOW_WIDTH - self.lightning_bolt_image.get_width()), 0))

    def draw_shadow_guardian_health_bar(self) -> None:
        if self.current_phase != 'shadow_guardian':
            return

        # --- animate display health ---
        if self.shadow_guardian.current_health > self.shadow_guardian.target_health:
            self.shadow_guardian.current_health = int(max(self.shadow_guardian.target_health,
                self.shadow_guardian.current_health - BOSS_HEALTH_CHANGE_SPEED))
                
        # shorthand
        current = self.shadow_guardian.current_health
        target  = self.shadow_guardian.target_health
        ratio   = self.shadow_guardian.health_ratio

        current_width = current / ratio
        target_width  = target / ratio

        bar_x = WINDOW_CENTER[0] - BOSS_HEALTH_BAR_LENGTH / 2
        bar_y = WINDOW_HEIGHT - 50

        # --- create surface for the whole bar ---
        bar_surface = pygame.Surface((BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT),
            pygame.SRCALPHA)

        # --- base bar: REAL health ---
        health_bar_rect = pygame.Rect(0, 0, target_width, BOSS_HEALTH_BAR_HEIGHT)
            
        pygame.draw.rect(bar_surface, COLORS['shadow_guardian_health_bar'], health_bar_rect, border_radius=2)

        # --- damage/transition bar ---
        if current_width > target_width:
            transition_width = current_width - target_width
            transition_rect = pygame.Rect(target_width, 0, transition_width, BOSS_HEALTH_BAR_HEIGHT)
            
            pygame.draw.rect(bar_surface, COLORS['shadow_guardian_health_bar_damage'], transition_rect, border_radius=1)

        # --- bar border ---
        border_rect = pygame.Rect(0, 0, BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT)
        
        pygame.draw.rect(bar_surface, COLORS['shadow_guardian_health_bar_border'], border_rect, width=3, border_radius=1)

        # --- adjust transparency ---
        bar_world_rect = pygame.Rect(bar_x, bar_y, BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT)
        
        # shadow guardian name
        shadow_guardian_name_shadow_surf = self.text_surfaces['shadow_guardian_name_shadow'].copy()
        shadow_guardian_name_surf = self.text_surfaces['shadow_guardian_name'].copy()

        if self.player.rect.colliderect(bar_world_rect):
            bar_surface.set_alpha(100) 
        else: bar_surface.set_alpha(255)
        if self.player.rect.colliderect(self.text_rects['shadow_guardian_name']):
            shadow_guardian_name_shadow_surf.set_alpha(100)
            shadow_guardian_name_surf.set_alpha(100)
        else: shadow_guardian_name_shadow_surf.set_alpha(255); shadow_guardian_name_surf.set_alpha(255)

        # --- draw bar surface and name ---
        self.screen.blit(bar_surface, (bar_x, bar_y))
        self.screen.blit(shadow_guardian_name_shadow_surf, self.text_rects['shadow_guardian_name_shadow'])
        self.screen.blit(shadow_guardian_name_surf, self.text_rects['shadow_guardian_name'])

    def draw_rotten_shadow_health_bar(self) -> None:
        if self.current_phase != 'rotten_shadow':
            return

        # --- animate display health ---
        if self.rotten_shadow.current_health > self.rotten_shadow.target_health:
            self.rotten_shadow.current_health = int(max(self.rotten_shadow.target_health,
                self.rotten_shadow.current_health - BOSS_HEALTH_CHANGE_SPEED))
                
        # shorthand
        current = self.rotten_shadow.current_health
        target  = self.rotten_shadow.target_health
        ratio   = self.rotten_shadow.health_ratio

        current_width = current / ratio
        target_width  = target / ratio

        bar_x = WINDOW_CENTER[0] - BOSS_HEALTH_BAR_LENGTH / 2
        bar_y = WINDOW_HEIGHT - 50

        # --- create surface for the whole bar ---
        bar_surface = pygame.Surface((BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT),
            pygame.SRCALPHA)

        # --- base bar: REAL health ---
        health_bar_rect = pygame.Rect(0, 0, target_width, BOSS_HEALTH_BAR_HEIGHT)
            
        pygame.draw.rect(bar_surface, COLORS['rotten_shadow_health_bar'], health_bar_rect, border_radius=2)

        # --- damage/transition bar ---
        if current_width > target_width:
            transition_width = current_width - target_width
            transition_rect = pygame.Rect(target_width, 0, transition_width, BOSS_HEALTH_BAR_HEIGHT)
            
            pygame.draw.rect(bar_surface, COLORS['rotten_shadow_health_bar_damage'], transition_rect, border_radius=1)

        # --- bar border ---
        border_rect = pygame.Rect(0, 0, BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT)
        
        pygame.draw.rect(bar_surface, COLORS['rotten_shadow_health_bar_border'], border_rect, width=3, border_radius=1)

        # --- adjust transparency ---
        bar_world_rect = pygame.Rect(bar_x, bar_y, BOSS_HEALTH_BAR_LENGTH, BOSS_HEALTH_BAR_HEIGHT)
        
        # rotten shadow name
        rotten_shadow_name_shadow_surf = self.text_surfaces['rotten_shadow_name_shadow'].copy()
        rotten_shadow_name_surf = self.text_surfaces['rotten_shadow_name'].copy()

        if self.player.rect.colliderect(bar_world_rect):
            bar_surface.set_alpha(100) 
        else: bar_surface.set_alpha(255)
        if self.player.rect.colliderect(self.text_rects['rotten_shadow_name']):
            rotten_shadow_name_shadow_surf.set_alpha(100)
            rotten_shadow_name_surf.set_alpha(100)
        else: rotten_shadow_name_shadow_surf.set_alpha(255); rotten_shadow_name_surf.set_alpha(255)

        # --- draw bar surface and name ---
        self.screen.blit(bar_surface, (bar_x, bar_y))
        self.screen.blit(rotten_shadow_name_shadow_surf, self.text_rects['rotten_shadow_name_shadow'])
        self.screen.blit(rotten_shadow_name_surf, self.text_rects['rotten_shadow_name'])

    def draw_hearts(self) -> None:
        alpha = 100 if self.player.rect.top < 55 and self.player.rect.left < 200 and self.state == 'play' else 255
        self.empty_heart.set_alpha(alpha)
        self.red_heart.set_alpha(alpha)
        self.blue_heart.set_alpha(alpha)
        self.purple_heart.set_alpha(alpha)

        self.screen.blit(self.red_heart if self.player.health > 0 else self.empty_heart, (25, 16))
        self.screen.blit(self.blue_heart if self.player.health > 1 else self.empty_heart, (75, 16))
        self.screen.blit(self.purple_heart if self.player.extra_life else self.empty_heart, (125, 16))

    def draw_score_text(self, text_color: str, text_shadow_color: str) -> None:
        '''Render text surfaces only when stats change.'''

        #render
        self.current_stats = (STATS['score'], STATS['record'])
        if self.current_stats != getattr(self, 'prev_stats', None) or getattr(self, 'change_score_color', False):
            self.change_score_color = False
            text = f"Score: {STATS['score']}  Record: {STATS['record']}"
            self.stats_text = self.fonts['stats'].render(text, True, text_color)
            self.stats_text_shadow = self.fonts['stats'].render(text, True, text_shadow_color)
            self.prev_stats = self.current_stats

        # change opacity if player is behind score text
        if self.player.rect.top < self.stats_text.get_height() + 20 and self.player.rect.left < self.stats_text.get_width() + 190 and self.player.rect.right > 190 and self.state == 'play':
            self.stats_text.set_alpha(100)
            self.stats_text_shadow.set_alpha(0)
        else:
            self.stats_text.set_alpha(255)
            self.stats_text_shadow.set_alpha(255)

        # draw
        self.screen.blit(self.stats_text_shadow, (190, 22))
        self.screen.blit(self.stats_text, (190, 20))

# --- Execute Lifecycle ---
if __name__ == '__main__':
    game = Game()
    atexit.register(lambda: save_runtime(game))
    atexit.register(pygame.display.quit)
    atexit.register(pygame.font.quit)
    atexit.register(pygame.mixer.quit)
    atexit.register(pygame.quit)
    game.run()
