from unittest import TestCase

from resources.load_test_resources import load_test_resource
from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction
from virtual_knitting_machine.machine_components.needles.Needle import Needle_Position
from virtual_knitting_machine.machine_components.yarn_management.Yarn_Carrier_Set import Yarn_Carrier_Set

from knitout_interpreter.knitout_execution import Knitout_Executer
from knitout_interpreter.knitout_execution_structures.Carriage_Pass import Carriage_Pass, carriage_pass_of_instructions, carriage_pass_typed_to_first_instruction
from knitout_interpreter.knitout_language.Knitout_Parser import parse_knitout
from knitout_interpreter.knitout_operations.needle_instructions import (
    Kick_Instruction,
    Knit_Instruction,
    Miss_Instruction,
    Split_Instruction,
    Tuck_Instruction,
    Xfer_Instruction, Drop_Instruction,
)


class TestCarriage_Pass(TestCase):

    def test_knit_tuck_pass(self):
        cp = Carriage_Pass(
            Knit_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1)),
            0,
            all_needle_rack=True,
        )
        t = Tuck_Instruction(Needle_Position(True, 2, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1))
        self.assertTrue(cp.can_add_instruction(t, 0, True))
        self.assertTrue(cp.add_instruction(t, 0, True))
        self.assertEqual(2, len(cp))

    def test_pass_of_instructions_knit_and_tuck(self):
        cs = Yarn_Carrier_Set(1)
        k = Knit_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, cs)
        t = Tuck_Instruction(Needle_Position(True, 2, is_slider=False), Carriage_Pass_Direction.Rightward, cs)
        cp = carriage_pass_of_instructions([k, t])
        self.assertEqual(2, len(cp))
        self.assertIsInstance(cp.last_instruction, Tuck_Instruction)

    def test_add_kicks_twice_records_all_kicks(self):
        cs = Yarn_Carrier_Set(1)
        k = Knit_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, cs)
        cp = carriage_pass_typed_to_first_instruction(k, 0, False)
        cp.add_kicks([Kick_Instruction(5, Carriage_Pass_Direction.Rightward, cs)])
        cp.add_kicks([Kick_Instruction(7, Carriage_Pass_Direction.Rightward, cs)])
        self.assertEqual(3, len(cp))
        self.assertTrue(cp.contains_instruction_type(Kick_Instruction))
        self.assertEqual(2, len(cp._instruction_types_to_needles[Kick_Instruction]))

    def test_add_kicks_from_generator(self):
        cs = Yarn_Carrier_Set(1)
        k = Knit_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, cs)
        cp = carriage_pass_typed_to_first_instruction(k, 0, False)
        cp.add_kicks(Kick_Instruction(s, Carriage_Pass_Direction.Rightward, cs) for s in (5, 6))
        self.assertEqual(3, len(cp))

    def test_all_needle_rightward_pass(self):
        cp = Carriage_Pass(
            Knit_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1)),
            0,
            all_needle_rack=True,
        )
        back_knit = Knit_Instruction(Needle_Position(False, 1, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1))
        self.assertTrue(cp.can_add_instruction(back_knit, 0, True))
        cp.add_instruction(back_knit, 0, True)
        self.assertEqual(2, len(cp))

    def test_all_needle_rightward_drops(self):
        cp = Carriage_Pass(
            Drop_Instruction(Needle_Position(True, 1, is_slider=False)),
            0,
            all_needle_rack=True,
        )
        back_drop = Drop_Instruction(Needle_Position(False, 1, is_slider=False))
        self.assertTrue(cp.can_add_instruction(back_drop, 0, True))
        cp.add_instruction(back_drop, 0, True)
        self.assertEqual(2, len(cp))

    def test_all_needle_pair_uses_pass_rack(self):
        cs = Yarn_Carrier_Set(1)
        front = Knit_Instruction(Needle_Position(True, 2, is_slider=False), Carriage_Pass_Direction.Rightward, cs)
        aligned_back = Needle_Position(False, 1, is_slider=False)
        self.assertEqual(front.needle.slot_by_racking(1), aligned_back.slot_by_racking(1))
        cp = carriage_pass_typed_to_first_instruction(front, 1, True)
        self.assertTrue(cp.add_instruction(Knit_Instruction(aligned_back, Carriage_Pass_Direction.Rightward, cs), 1, True))

    def test_all_needle_racked(self):
        codes = parse_knitout(load_test_resource("all_needle_racked.k"), pattern_is_file=True)
        executer = Knitout_Executer(codes)
        for carriage_pass in executer.carriage_passes:
            self.assertGreater(len(carriage_pass), 2, f"Found a shortened carriage pass {carriage_pass}")

    def test_add_kicks_to_end(self):
        knits = [Knit_Instruction(Needle_Position(True, i, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1)) for i in range(1, 4)]
        cp = carriage_pass_of_instructions(knits)
        kicks = [Kick_Instruction(5, Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1))]
        cp.add_kicks(kicks)
        self.assertTrue(isinstance(cp.last_instruction, Kick_Instruction))
        self.assertEqual(cp.last_needle.position, 5)

        knits = [Knit_Instruction(Needle_Position(True, i, is_slider=False), Carriage_Pass_Direction.Leftward, Yarn_Carrier_Set(1)) for i in range(4, 1, -1)]
        cp = carriage_pass_of_instructions(knits)
        kicks = [Kick_Instruction(1, Carriage_Pass_Direction.Leftward, Yarn_Carrier_Set(1))]
        cp.add_kicks(kicks)
        self.assertTrue(isinstance(cp.last_instruction, Kick_Instruction))
        self.assertEqual(cp.last_needle.position, 1)

        cp = carriage_pass_of_instructions(knits)
        kicks = [Kick_Instruction(5, Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(2))]
        try:
            cp.add_kicks(kicks)
            self.fail("Kick with wrong carrier should raise value error.")
        except ValueError as _e:
            pass

    def test_inject_kicks(self):
        knits = [Knit_Instruction(Needle_Position(True, i, is_slider=False), Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1)) for i in range(2, 6, 2)]
        cp = carriage_pass_of_instructions(knits)
        kicks = [Kick_Instruction(i, Carriage_Pass_Direction.Rightward, Yarn_Carrier_Set(1)) for i in range(1, 7, 2)]
        cp.add_kicks(kicks)
        for i in range(1, 7, 2):
            kick = cp.instruction_by_slot(i)
            self.assertTrue(isinstance(kick, Kick_Instruction))

    def test_carrier_set_knit_pass(self):
        cs = Yarn_Carrier_Set(1)
        knits = [Knit_Instruction(Needle_Position(True, i, is_slider=False), Carriage_Pass_Direction.Rightward, cs) for i in range(1, 4)]
        cp = carriage_pass_of_instructions(knits)
        self.assertEqual(cp.carrier_set, cs)
        self.assertTrue(cp.add_instruction(Tuck_Instruction(Needle_Position(True, 5, is_slider=False), Carriage_Pass_Direction.Rightward, cs), 0, False))
        self.assertEqual(cp.carrier_set, cs)
        cp.add_kicks([Kick_Instruction(8, Carriage_Pass_Direction.Rightward, cs)])
        self.assertEqual(cp.carrier_set, cs)

    def test_carrier_set_multiple_carriers(self):
        cs = Yarn_Carrier_Set([1, 2])
        cp = carriage_pass_of_instructions([Knit_Instruction(Needle_Position(False, i, is_slider=False), Carriage_Pass_Direction.Leftward, cs) for i in range(3, 0, -1)])
        self.assertEqual(cp.carrier_set, cs)
        self.assertNotEqual(cp.carrier_set, Yarn_Carrier_Set(1))

    def test_carrier_set_miss_and_split_passes(self):
        cs = Yarn_Carrier_Set(3)
        miss_pass = carriage_pass_of_instructions([Miss_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, cs)])
        self.assertEqual(miss_pass.carrier_set, cs)
        split = Split_Instruction(Needle_Position(True, 1, is_slider=False), Carriage_Pass_Direction.Rightward, Needle_Position(False, 1, is_slider=False), cs)
        split_pass = carriage_pass_of_instructions([split])
        self.assertEqual(split_pass.carrier_set, cs)

    def test_carrier_set_undirected_pass_raises(self):
        xfer = Xfer_Instruction(Needle_Position(True, 1, is_slider=False), Needle_Position(False, 1, is_slider=False))
        cp = carriage_pass_typed_to_first_instruction(xfer, 0, False)
        with self.assertRaises(TypeError):
            _ = cp.carrier_set  # type: ignore[misc]

    def test_xfer_pass_merge(self):
        xfers = [Xfer_Instruction(Needle_Position(True, i, is_slider=False), Needle_Position(False, i, is_slider=False)) for i in range(4)]
        cp = carriage_pass_typed_to_first_instruction(xfers[0], 0, False)
        for xfer in xfers[1:]:
            self.assertTrue(cp.add_instruction(xfer,0, False))
        self.assertFalse(cp.add_instruction(Xfer_Instruction(Needle_Position(False, 1, is_slider=False), Needle_Position(True, 1, is_slider=False)), 0, False))
