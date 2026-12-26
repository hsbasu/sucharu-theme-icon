xcursorgen = find_program('xcursorgen')
renderer = files('src/render_bitmaps')
inputs = run_command('find', meson.current_source_dir() / 'src/config',
  meson.current_source_dir() / 'src/svg/default',
  meson.current_source_dir() / 'src/svg/dark',
  '-type', 'f', check: true).stdout().strip().split('\n')

# Retain the case-sensitive cursor names used by existing desktop settings.
variants = {'Light': '#fefefe', 'Dark': '#1a1a1a', 'Yellow': '#ffff00'}
foreach accent : ['default'] + enabled_accent_colors
  palette = configure_file(
    input: accent_colors_definitions_scss,
    output: accent + '.scss',
    configuration: {
      'sucharu_dark_variant': 'false',
      'sucharu_accent_color': accent,
      'sucharu_theme_entry_point': '/dev/null',
    })
  info = run_command(sassc, '-I', meson.project_source_root() / 'common',
                     palette, check: true).stderr()
  color = info.split(' Accent color is ')[1].strip().split('\n')[0]
  name = accent == 'default' ? 'Green' : accent.substring(0, 1).to_upper() + accent.substring(1)
  variants += {name: color}
endforeach

foreach name, color : variants
  theme = 'Sucharu-' + name
  target = custom_target(theme,
    output: theme,
    depend_files: inputs + renderer,
    command: [python, renderer, '@OUTPUT@', color, get_option('cursor-sizes'), xcursorgen],
    build_by_default: true)
  test(theme, python, args: [files('test.py'), target.full_path(), get_option('cursor-sizes')],
       depends: target)
  meson.add_install_script(python, files('install.py'), target.full_path(),
                           get_option('datadir') / 'icons', install_tag: 'runtime')
endforeach
