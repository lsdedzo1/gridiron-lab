#include "../alumni/engine.cpp"
#include <cassert>
int main() {
  int score[2] = {0, 0}, position = 70, toGo = 2, down = 4, start = 39,
      clock = 37;
  bool change = true;
  // A takeaway with a nine-yard return should keep the new spot and clock.
  resolveScrimmage(change, position, 0, toGo, down, start, clock, score, 0);
  assert(change && start == 39 && down == 4 && clock == 37);
  // A normal fourth-down stop should award the ball at the spot.
  change = false;
  resolveScrimmage(change, position, 1, toGo, down, start, clock, score, 0);
  assert(change && start == 29 && clock == 11);
  // Fourth-down conversions keep possession.
  change = false;
  down = 4;
  toGo = 2;
  resolveScrimmage(change, position, 3, toGo, down, start, clock, score, 0);
  assert(!change && down == 1 && toGo == 10 && position == 74);
}
