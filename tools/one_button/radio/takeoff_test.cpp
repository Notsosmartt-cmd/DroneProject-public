// The take-off model (make_model.py) run on the Pocket's own firmware code, EdgeTX 1fdb58ba: read by its reader, mixed by its
// mixer, its clock stepped by hand. Built and run by test_model.sh. TAKEOFF_MODEL: the file; TAKEOFF_CSV: the good press's channels.
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include "gtests.h"
#include "input_mapping.h"
#include "storage/yaml/yaml_datastructs.h"
#include "storage/yaml/yaml_parser.h"
#include "storage/yaml/yaml_tree_walker.h"

static const int STAB = 988, POS = 2012, TAKEOFF = 1244, HOLD = 1413, LAND = 1756, LOW = 988, HIGH = 2012;

class TakeoffModel : public OpenTxTest
{
 protected:
  enum { SA, SB, SC, SD, SE };
  double t = 0;
  int ticks = 0;
  FILE* csv = nullptr;

  void boot()
  {
    std::ifstream f(getenv("TAKEOFF_MODEL"), std::ios::binary);
    std::string s((std::istreambuf_iterator<char>(f)), {});
    ASSERT_GT(s.size(), 1000u);
    memset(&g_model, 0, sizeof(g_model));
    YamlTreeWalker tree;
    tree.reset(get_modeldata_nodes(), (uint8_t*)&g_model);
    YamlParser yp;
    yp.init(YamlTreeWalker::get_parser_calls(), &tree);
    yp.set_eof();
    yp.parse(s.c_str(), s.size());
    ASSERT_EQ(g_model.logicalSw[10].func, LS_FUNC_AND);
    loadCurves();                                          // as the radio does after it has read a model (postModelLoad)
    g_eeGeneral.stickMode = 1;                             // the owner's radio.yml: throttle on the left stick
    for (int i : {0, 1, 3}) anaSetFiltered(inputMappingConvertMode(i), 0);
    MIXER_RESET();
    lastFlightMode = 255;
  }
  void sw(int i, int state) { simuSetSwitch(i, state); }      // -1 up, 0 middle, 1 down
  void thr(int pct) { anaSetFiltered(inputMappingConvertMode(THR_STICK), pct * 1024 / 100); }
  int us(int ch) { return 1500 + channelOutputs[ch - 1] / 2; }
  void run(double s)
  {
    for (int n = int(s * 100 + 0.5); n-- > 0; t += 0.01) {
      evalMixes(1);
      if (++ticks % 10 == 0) logicalSwitchesTimerTick();
      if (csv) fprintf(csv, "%.2f,%d,%d,%d,%d,%d,%d,%d,%d\n", t, us(1), us(2), us(3), us(4), us(5), us(6), us(7), us(8));
    }
  }
  void press(double s = 0.3) { sw(SE, 1); run(s); sw(SE, -1); run(0.3); }
  void ready() { sw(SA, -1); sw(SB, 1); sw(SC, -1); sw(SD, -1); sw(SE, -1); thr(-100); boot(); run(1); }
  void is(int mode, int arm, int follow, const char* what)
  {
    EXPECT_NEAR(us(6), mode, 4) << what << " at " << t;
    EXPECT_NEAR(us(7), arm, 4) << what << " at " << t;
    EXPECT_NEAR(us(8), follow, 4) << what << " at " << t;
  }
};

TEST_F(TakeoffModel, good_press)
{
  ready();
  if (getenv("TAKEOFF_CSV")) csv = fopen(getenv("TAKEOFF_CSV"), "w");
  is(POS, LOW, LOW, "waiting");
  sw(SE, 1); run(0.25);
  EXPECT_NEAR(us(6), TAKEOFF, 4);
  run(0.35); sw(SE, -1);
  is(TAKEOFF, HIGH, LOW, "pressed");
  run(18); is(TAKEOFF, HIGH, LOW, "still taking off");
  run(2.2); is(HOLD, LOW, LOW, "hover");
  run(60); is(HOLD, LOW, LOW, "goes on hovering");
  sw(SD, 1); run(0.2); is(HOLD, LOW, HIGH, "Follow on");
  sw(SD, -1); run(0.2); is(HOLD, LOW, LOW, "Follow off");
  thr(0); sw(SB, 0); run(0.2);
  EXPECT_NEAR(us(6), 1500, 4);
  if (csv) fclose(csv);
  csv = nullptr;
}
TEST_F(TakeoffModel, arm_comes_after_the_mode)
{
  ready(); sw(SE, 1);
  double tm = 0, ta = 0;
  for (int i = 0; i < 100; i++) { run(0.01); if (!tm && us(6) < 1300) tm = t; if (!ta && us(7) > 1900) ta = t; }
  EXPECT_GT(tm, 0); EXPECT_GE(ta - tm, 0.1); EXPECT_LE(ta - tm, 0.4);
}
TEST_F(TakeoffModel, held_at_switch_on)
{
  sw(SA, -1); sw(SB, 1); sw(SC, -1); sw(SD, -1); sw(SE, 1); thr(-100); boot();
  run(5); is(POS, LOW, LOW, "held since switch-on");
  sw(SE, -1); run(1); is(POS, LOW, LOW, "let go");
  press(); is(TAKEOFF, HIGH, LOW, "a fresh press counts");
}
TEST_F(TakeoffModel, throttle_up) 
{
  ready(); int low = us(3); thr(-50); run(0.3);
  EXPECT_NEAR(low, LOW, 4); EXPECT_NEAR(us(3), 1244, 8);   // the stick moved here is the one on channel 3
  press(); run(1); is(POS, LOW, LOW, "throttle up");
}
TEST_F(TakeoffModel, held_then_throttle_down)
{
  ready(); thr(0); run(0.3); sw(SE, 1); run(1); thr(-100); run(2); is(POS, LOW, LOW, "held while the throttle comes down");
}
TEST_F(TakeoffModel, held_then_position)
{
  ready(); sw(SB, -1); run(0.3); sw(SE, 1); run(1); sw(SB, 1); run(2); is(POS, LOW, LOW, "held while SB comes to Position");
}
TEST_F(TakeoffModel, mode_switch_elsewhere)
{
  ready(); sw(SB, -1); run(0.3); press(); run(1); is(STAB, LOW, LOW, "Stabilized");
  sw(SB, 0); run(0.3); press(); run(1); is(1500, LOW, LOW, "Altitude");
}
TEST_F(TakeoffModel, follow_already_on) { ready(); sw(SD, 1); run(0.3); press(); run(1); is(POS, LOW, HIGH, "Follow on"); }
TEST_F(TakeoffModel, second_press_in_the_climb)
{
  ready(); press(); run(5); press(); run(5); is(TAKEOFF, HIGH, LOW, "climb"); run(10); is(HOLD, LOW, LOW, "20 s from the first press");
}
TEST_F(TakeoffModel, press_in_the_hover_and_after_landing)
{
  ready(); press(); run(25); press(); run(1); is(HOLD, LOW, LOW, "press in the hover"); run(60); press(); run(1); is(HOLD, LOW, LOW, "press after landing");
}
TEST_F(TakeoffModel, follow_waits_for_the_takeoff)
{
  if (getenv("TAKEOFF_EARLY")) return;
  ready(); press(); run(5); sw(SD, 1); run(1); is(TAKEOFF, HIGH, LOW, "Follow asked for in the climb");
  run(14); run(0.2); double hold = 0, fol = 0; (void)hold;
  for (int i = 0; i < 200 && !fol; i++) { run(0.01); if (us(8) > 1900) fol = t; }
  EXPECT_GT(fol, 0); is(HOLD, LOW, HIGH, "Follow after it");
}
TEST_F(TakeoffModel, early_follow_ends_the_takeoff)        // the second file, make_model.py --early
{
  if (!getenv("TAKEOFF_EARLY")) return;
  ready(); press(); run(7); is(TAKEOFF, HIGH, LOW, "climb");
  sw(SD, 1);
  double hold = 0, fol = 0;
  for (int i = 0; i < 200 && !fol; i++) { run(0.01); if (!hold && abs(us(6) - HOLD) < 5) hold = t; if (us(8) > 1900) fol = t; EXPECT_GT(us(7), 1900); }
  EXPECT_GT(hold, 0); EXPECT_GE(fol - hold, 0.3); EXPECT_LE(fol - hold, 0.8);
  run(5); is(HOLD, HIGH, HIGH, "following, the arm channel still up");
  run(10); is(HOLD, LOW, HIGH, "20 s after the press: the arm channel down, no new mode");
  sw(SD, -1); run(0.2); is(HOLD, LOW, LOW, "Follow off: Hold, no second climb");
  sw(SD, 1); run(0.2); is(HOLD, LOW, HIGH, "and on again");
}
TEST_F(TakeoffModel, early_follow_off_again_in_the_climb)
{
  if (!getenv("TAKEOFF_EARLY")) return;
  ready(); press(); run(7); sw(SD, 1); run(1); sw(SD, -1); run(0.3); is(HOLD, HIGH, LOW, "off again: Hold, it does not climb on");
  run(3); is(HOLD, HIGH, LOW, "stays");
}
TEST_F(TakeoffModel, early_follow_asked_for_too_soon)
{
  if (!getenv("TAKEOFF_EARLY")) return;
  ready(); press(); run(2); sw(SD, 1); run(2); is(TAKEOFF, HIGH, LOW, "not before 6 s"); run(3); is(HOLD, HIGH, HIGH, "then by itself");
}
TEST_F(TakeoffModel, early_follow_pilot_takes_over)
{
  if (!getenv("TAKEOFF_EARLY")) return;
  ready(); press(); run(7); sw(SD, 1); run(2); sw(SB, 0); run(0.15); EXPECT_NEAR(us(6), 1500, 4); EXPECT_NEAR(us(7), LOW, 4);
  sw(SD, -1); sw(SB, 1); run(1); is(POS, LOW, LOW, "free again"); press(); run(10); is(TAKEOFF, HIGH, LOW, "the next take-off is whole"); run(12); is(HOLD, LOW, LOW, "hover");
}
TEST_F(TakeoffModel, pilot_takes_over_at_once)
{
  ready(); press(); run(5); sw(SB, 0); run(0.15); is(1500, LOW, LOW, "SB to Altitude in the climb"); run(30); is(1500, LOW, LOW, "stays with the pilot");
}
TEST_F(TakeoffModel, second_try_gets_its_full_20_s)
{
  ready(); press(); run(10); sw(SB, 0); run(1); sw(SB, 1); run(1); is(POS, LOW, LOW, "let go"); press(); run(18); is(TAKEOFF, HIGH, LOW, "second try"); run(3); is(HOLD, LOW, LOW, "done");
}
TEST_F(TakeoffModel, flying_by_hand_is_unchanged)
{
  ready(); sw(SB, -1); thr(20); sw(SD, 1); run(1); is(STAB, LOW, HIGH, "by hand"); sw(SD, -1); sw(SB, 1); run(1); is(POS, LOW, LOW, "Position");
}
TEST_F(TakeoffModel, kill_works_in_every_phase)
{
  ready(); int safe = us(5); press(); run(3); sw(SA, 1); run(0.1); EXPECT_NEAR(us(5), HIGH, 4); sw(SA, -1); run(0.1); EXPECT_NEAR(us(5), safe, 2);
  run(25); sw(SA, 1); run(0.1); EXPECT_NEAR(us(5), HIGH, 4);
}
// SC down: land where it is (2026-12-17). Over everything but the kill; Follow off; the arm channel untouched.
TEST_F(TakeoffModel, land_from_the_hover)
{
  ready(); press(); run(25); is(HOLD, LOW, LOW, "hover");
  sw(SC, 1); run(0.1); is(LAND, LOW, LOW, "SC down: Land");
  run(30); is(LAND, LOW, LOW, "stays Land");
  sw(SC, -1); run(0.2); is(HOLD, LOW, LOW, "SC up again: Hold");
  sw(SB, 0); run(0.15); EXPECT_NEAR(us(6), 1500, 4) << "SB gives the modes back";
  sw(SB, 1); run(0.5); is(POS, LOW, LOW, "free again");
}
TEST_F(TakeoffModel, land_in_the_climb_keeps_the_arm_channel)
{
  ready(); press(); run(5); is(TAKEOFF, HIGH, LOW, "climb");
  sw(SC, 1); run(0.1); is(LAND, HIGH, LOW, "Land, the arm channel still up");
  sw(SC, -1); run(0.2); is(HOLD, HIGH, LOW, "SC up in the climb: Hold, no climb again");
  run(16); is(HOLD, LOW, LOW, "20 s on: the arm channel down by itself");
}
TEST_F(TakeoffModel, land_while_following)
{
  ready(); press(); run(25); sw(SD, 1); run(0.3); is(HOLD, LOW, HIGH, "following");
  sw(SC, 1); run(0.1); is(LAND, LOW, LOW, "Land and Follow off together");
}
TEST_F(TakeoffModel, land_flying_by_hand)
{
  ready(); sw(SB, -1); thr(20); run(1); is(STAB, LOW, LOW, "by hand");
  sw(SC, 1); run(0.1); is(LAND, LOW, LOW, "SC down: Land");
  sw(SC, -1); run(0.1); is(STAB, LOW, LOW, "SC up: Stabilized again");
}
TEST_F(TakeoffModel, land_does_not_stop_the_kill)
{
  ready(); press(); run(25); sw(SC, 1); run(0.1); sw(SA, 1); run(0.1); EXPECT_NEAR(us(5), HIGH, 4);
}
TEST_F(TakeoffModel, a_new_press_after_a_landing_is_whole)
{
  ready(); press(); run(25); sw(SC, 1); run(30); sw(SC, -1); sw(SB, 0); run(1); sw(SB, 1); run(1); is(POS, LOW, LOW, "landed, SB through");
  press(); run(5); is(TAKEOFF, HIGH, LOW, "the next take-off"); run(16); is(HOLD, LOW, LOW, "hover");
}
TEST_F(TakeoffModel, land_on_the_ground_starts_nothing)
{
  ready(); sw(SC, 1); run(1); is(LAND, LOW, LOW, "on the ground"); press(); run(2); EXPECT_NEAR(us(7), LOW, 4) << "a press with SC down does not arm";
}
TEST_F(TakeoffModel, land_recorded)                        // played into PX4 by takeoff_case.py (cases/radio_land.json)
{
  ready();
  if (getenv("TAKEOFF_LAND_CSV")) csv = fopen(getenv("TAKEOFF_LAND_CSV"), "w");
  press(); run(30); sw(SC, 1); run(45);
  if (csv) fclose(csv);
  csv = nullptr;
}
TEST_F(TakeoffModel, whole_flight_recorded)                 // played into PX4 by takeoff_case.py (cases/radio1.json)
{
  ready();
  if (getenv("TAKEOFF_FLIGHT_CSV")) csv = fopen(getenv("TAKEOFF_FLIGHT_CSV"), "w");
  press(); run(40); is(HOLD, LOW, LOW, "hover");
  sw(SB, 0); run(0.5); sw(SB, 1); run(0.5); is(POS, LOW, LOW, "down: Position with the throttle at the bottom");
  run(45);
  if (csv) fclose(csv);
  csv = nullptr;
}
