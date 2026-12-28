# For upstream

What could go back to [RealDeuce/ThePIT](https://github.com/RealDeuce/ThePIT).
Nothing has been sent; David decides.

- The year in the Log of Day: `show_log_page` in `src/pit/log.c` subtracts 1900,
  so 2026 is shown as 126.
- OpenDoors: CP437's 1 to 31 in the UTF-8 output (`ODEncodeCP437` in
  `src/ODCom.c`). Its Windows console code already has the right table.
  Blackjack on a UTF-8 terminal shows it: no suits, and a crooked border.
- OpenDoors on Windows does not see the console window close, so a fight in
  progress is lost there; on Unix a hangup saves it.
- The local game without arguments (`src/pit/home.c`), if they want it.
