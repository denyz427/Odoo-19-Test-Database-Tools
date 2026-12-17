{
 'rankdir': 'TB',
 'nodes': [
  ('imp', 'start', {'en': 'Import module'}),
  ('g', 'dec', {'en': 'Address contains "test"\nAND database neutralized?'}),
  ('stop', 'warn', {'en': 'Import cancelled:\nnothing installed, nothing changed'}),
  ('menu', 'box', {'en': 'Settings > DM Reset Passwords & PINs\n(preview dialog, password "a")'}),
  ('btn', 'box', {'en': 'Change All (confirm)\n= save password, start'}),
  ('loop', 'box', {'en': 'One round (one transaction, max ~10 s):\nset password for the next users,\n5 users per write, ordered by ID'}),
  ('more', 'dec', {'en': 'Users left?'}),
  ('note', 'note', {'en': 'Progress notification\n"Passwords of X of Y users changed. Keep this tab open."\n→ browser starts the next round'}),
  ('pin', 'box', {'en': 'Clear PIN of all employees'}),
  ('un', 'box', {'en': 'Uninstall this module itself'}),
  ('done', 'end', {'en': 'Notification "DONE ..." (sticky)'}),
 ],
 'edges': [
  ('imp', 'g'), ('g', 'stop', {'en': 'no'}), ('g', 'menu', {'en': 'yes'}),
  ('menu', 'btn'), ('btn', 'loop'), ('loop', 'more'),
  ('more', 'note', {'en': 'yes'}), ('note', 'loop', None, {'style': 'dashed'}),
  ('more', 'pin', {'en': 'no'}), ('pin', 'un'), ('un', 'done'),
 ],
}
