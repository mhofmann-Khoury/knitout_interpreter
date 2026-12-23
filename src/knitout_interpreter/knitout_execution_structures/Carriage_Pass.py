"""Module containing the Carriage Pass class."""

from collections.abc import Iterable, Iterator, Sequence
from typing import Any, ClassVar, Self, TypeGuard, overload

from virtual_knitting_machine.machine_components.carriage_system.Carriage_Pass_Direction import Carriage_Pass_Direction
from virtual_knitting_machine.machine_components.needles.Needle import (
    Needle_Position,
    Needle_Specification,
)
from virtual_knitting_machine.machine_components.yarn_management.Yarn_Carrier_Set import Yarn_Carrier_Set

from knitout_interpreter.knitout_execution_structures.Knitout_Knitting_Machine import Knitout_Knitting_Machine
from knitout_interpreter.knitout_operations.Knitout_Line import (
    Knitout_Comment_Line,
    Knitout_No_Op,
)
from knitout_interpreter.knitout_operations.needle_instructions import (
    Directed_Instruction,
    Drop_Instruction,
    Kick_Instruction,
    Knit_Pass_Instruction,
    Miss_Instruction,
    Needle_Instruction,
    Split_Instruction,
    Two_Needle_Instruction,
    Xfer_Instruction,
    Yarn_to_Needle_Instruction,
)
from knitout_interpreter.knitout_operations.Pause_Instruction import Pause_Instruction
from knitout_interpreter.knitout_operations.Rack_Instruction import Rack_Instruction


class Carriage_Pass[Pass_Instruction_Type: Knit_Pass_Instruction | Drop_Instruction | Miss_Instruction | Split_Instruction | Xfer_Instruction]:
    """Manages knitout operations that are organized in a single carriage pass.

    Notes:
        Pass_Instruction_Type is the family of instructions the pass accepts (e.g., Knit_Pass_Instruction for knits, tucks, and kicks), not the first instruction's concrete class.
        Build passes with carriage_pass_typed_to_first_instruction or carriage_pass_of_instructions to get this typing automatically.

    Attributes:
        all_needle_rack (bool): True if this carriage pass is set to allow all needle racking.
        rack (int): The offset racking alignment for the carriage pass.
    """

    def __new__(cls, *args: Any, **kwargs: Any) -> Self:
        """
        Counts the number of carriage passes created while running a program. Ensures a unique identifier for each carriage pass.
        """
        instance = super().__new__(cls)
        instance._creation_time = Carriage_Pass._next_cp()
        return instance

    @overload
    def __init__(self: "Carriage_Pass[Knit_Pass_Instruction]", first_instruction: Knit_Pass_Instruction, rack: int, all_needle_rack: bool): ...

    @overload
    def __init__(self: "Carriage_Pass[Miss_Instruction]", first_instruction: Miss_Instruction, rack: int, all_needle_rack: bool): ...

    @overload
    def __init__(self: "Carriage_Pass[Drop_Instruction]", first_instruction: Drop_Instruction, rack: int, all_needle_rack: bool): ...

    @overload
    def __init__(self: "Carriage_Pass[Split_Instruction]", first_instruction: Split_Instruction, rack: int, all_needle_rack: bool): ...

    @overload
    def __init__(self: "Carriage_Pass[Xfer_Instruction]", first_instruction: Xfer_Instruction, rack: int, all_needle_rack: bool): ...

    def __init__(self: "Carriage_Pass[Any]", first_instruction: Any, rack: int, all_needle_rack: bool):
        """Initialize a new carriage pass with the first instruction.

        Args:
            first_instruction (Yarn_to_Needle_Instruction | Xfer_Instruction): The first needle instruction in this carriage pass.
            rack (int): The rack position for this carriage pass.
            all_needle_rack (bool): Whether this pass uses all-needle racking.
        """
        self._pause_instruction: Pause_Instruction | None = None
        self.all_needle_rack: bool = all_needle_rack
        self.rack: int = rack
        self._instructions: list[Pass_Instruction_Type] = [first_instruction]
        self._needles_to_instruction: dict[Needle_Specification, Pass_Instruction_Type] = {first_instruction.needle: first_instruction}
        self._instruction_types_to_needles: dict[type[Pass_Instruction_Type], dict[Needle_Specification, Pass_Instruction_Type]] = {
            type(first_instruction): {first_instruction.needle: first_instruction}
        }

    @property
    def has_pause(self) -> bool:
        """
        Returns:
            bool: Whether a pause instruction occurs associated with this carriage pass.
        """
        return self._pause_instruction is not None

    @property
    def first_instruction(self) -> Pass_Instruction_Type:
        """Get the first instruction given to carriage pass.

        Returns:
            Needle_Instruction: First instruction given to carriage pass.
        """
        return self._instructions[0]

    @staticmethod
    def is_yarn_pass(cp: object) -> TypeGuard["Carriage_Pass[Knit_Pass_Instruction | Miss_Instruction | Split_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Knit_Pass_Instruction | Miss_Instruction | Split_Instruction]]: True if the carriage pass is a yarn pass, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, (Knit_Pass_Instruction, Miss_Instruction, Split_Instruction))

    @staticmethod
    def is_directed_pass(cp: object) -> TypeGuard["Carriage_Pass[Knit_Pass_Instruction | Miss_Instruction | Split_Instruction | Drop_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Knit_Pass_Instruction | Miss_Instruction | Split_Instruction | Drop_Instruction]]: True if the carriage pass is directed, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, (Knit_Pass_Instruction, Miss_Instruction, Split_Instruction, Drop_Instruction))

    @staticmethod
    def is_two_needle_pass(cp: object) -> TypeGuard["Carriage_Pass[Xfer_Instruction | Split_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Xfer_Instruction | Split_Instruction]]: True if the carriage pass is an xfer or split pass, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, (Xfer_Instruction | Split_Instruction))

    @staticmethod
    def is_xfer_pass(cp: object) -> TypeGuard["Carriage_Pass[Xfer_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Xfer_Instruction]]: True if the carriage pass is a xfer pass, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, Xfer_Instruction)

    @staticmethod
    def is_drop_pass(cp: object) -> TypeGuard["Carriage_Pass[Drop_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Drop_Instruction]]: True if the carriage pass is a drop pass, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, Drop_Instruction)

    @staticmethod
    def is_kickable_pass(cp: object) -> TypeGuard["Carriage_Pass[Knit_Pass_Instruction]"]:
        """
        Args:
            cp (object): The carriage pass to check.

        Returns:
            TypeGuard[Carriage_Pass[Knit_Pass_Instruction]]: True if the carriage pass can contain kickbacks, False otherwise.
        """
        return isinstance(cp, Carriage_Pass) and isinstance(cp.first_instruction, Knit_Pass_Instruction)

    @property
    def carrier_set[Yarn_Instruction_Type: Knit_Pass_Instruction | Miss_Instruction | Split_Instruction](self: "Carriage_Pass[Yarn_Instruction_Type]") -> Yarn_Carrier_Set:
        """Get the carrier set shared by all instructions in this carriage pass.

        Returns:
            Yarn_Carrier_Set: The carrier set used by every instruction in this carriage pass.

        Note:
            Only available (to type checkers) on carriage passes whose instruction type is a Yarn_to_Needle_Instruction.

        Raises:
            TypeError: If this carriage pass has instructions that do not use a yarn carrier (e.g., xfers and drops).
        """
        if not Carriage_Pass.is_yarn_pass(self):
            raise TypeError(f"Carriage passes of {type(self.first_instruction).__name__} instructions do not have a carrier set.")
        return self.first_instruction.carrier_set

    @property
    def direction(self) -> Carriage_Pass_Direction:
        """
        Returns:
            Carriage_Pass_Direction: The direction of this carriage pass.

        Notes:
            - While Drop_Instructions and Xfer_Instructions have no specified direction, they move in the rightward pass. Thus, they will always return Rightward.
            - Only available (to type checkers) on carriage passes who have a direction.

        Raises:
            TypeError: If this carriage pass does not have a specified direction (i.e., Xfers).
        """
        if not Carriage_Pass.is_directed_pass(self):
            raise TypeError(f"Carriage passes of {type(self.first_instruction).__name__} instructions are not directed.")
        if Carriage_Pass.is_yarn_pass(self):
            return self.first_instruction.direction
        return Carriage_Pass_Direction.Rightward  # Drops and Xfers move in rightward pass

    @property
    def last_instruction(self) -> Pass_Instruction_Type:
        """Get the last instruction executed in the carriage pass.

        Returns:
            Needle_Instruction: Last instruction executed in the given carriage pass.
        """
        return self._instructions[-1]

    @property
    def needles(self) -> list[Needle_Specification]:
        """
        Returns:
            list[Needle_Specification]: Needles in order given by instruction set.
        """
        return [i.needle for i in self._instructions]

    @property
    def needle_slots(self) -> set[int]:
        """
        Returns:
            set[int]: The needle slot indices of needles used in this carriage pass.
        """
        return {n.slot_by_racking(self.rack) for n in self.needles}

    @property
    def last_needle(self) -> Needle_Specification:
        """Get the needle at the end of the ordered instructions.

        Returns:
            Needle_Specification: Needle at the end of the ordered instructions.
        """
        return self.needles[-1]

    @property
    def first_needle(self) -> Needle_Specification:
        """
        Returns:
            Needle_Specification: The needle at the beginning of the ordered instructions.
        """
        return self.needles[0]

    @property
    def leftmost_slot(self) -> int:
        """
        Returns:
            int: The slot index of the leftmost needle in this carriage pass.
        """
        return min(self.first_needle.slot_by_racking(self.rack), self.last_needle.slot_by_racking(self.rack))

    @property
    def rightmost_slot(self) -> int:
        """
        Returns:
            int: The slot index of the rightmost needle in this carriage pass.
        """
        return max(self.first_needle.slot_by_racking(self.rack), self.last_needle.slot_by_racking(self.rack))

    @property
    def carriage_pass_range(self) -> tuple[int, int]:
        """
        Returns:
            tuple[int, int]:  The leftmost position and rightmost position in the carriage pass.
        """
        return self.leftmost_slot, self.rightmost_slot

    @property
    def instruction_set(self) -> set[Pass_Instruction_Type]:
        """
        Returns:
            set[Pass_Instruction_Type]: An unordered set of the instructions in the carriage pass.
        """
        return set(self._instructions)

    @property
    def rightward_sorted_needles(self) -> list[Needle_Specification]:
        """
        Returns:
           list[Needle_Specification]: List of needles in the carriage pass sorted from left to right.
        """
        return Carriage_Pass_Direction.Rightward.sort_needles(self._needles_to_instruction.keys(), self.rack)

    @property
    def leftward_sorted_needles(self) -> list[Needle_Specification]:
        """
        Returns:
            list[Needle_Specification]: List of needles in the carriage pass sorted from right to left.
        """
        return Carriage_Pass_Direction.Leftward.sort_needles(self._needles_to_instruction.keys(), self.rack)

    @property
    def sorted_needles(self) -> list[Needle_Specification]:
        """
        Returns:
            list[Needle_Specification]: List of needles in carriage pass sorted by direction of carriage pass or from left to right if instructions are undirected.
        """
        return self.direction.sort_needles(self.needles, self.rack)

    def instruction_by_needle(self, needle: Needle_Specification) -> Pass_Instruction_Type:
        """
        Args:
            needle (Needle_Specification): The needle to find the instruction of.

        Returns:
            Pass_Instruction_Type: The instruction that operates on the given needle.

        Raise:
            KeyError: If the needle is not in the carriage pass.
        """
        return self._needles_to_instruction[needle]

    def instruction_on_slot(self, slot: int | Needle_Specification) -> bool:
        """
        Args:
            slot (int | Needle_Specification): The slot index or a needle on that slot to check for.

        Returns:
            bool: True if the carriage pass has at least one instruction on the given slot, False otherwise.
        """
        return slot in self.needle_slots if isinstance(slot, int) else slot.slot_by_racking(self.rack) in self.needle_slots

    def instruction_by_slot(self, slot: int) -> Pass_Instruction_Type | tuple[Pass_Instruction_Type, Pass_Instruction_Type]:
        """
        Args:
            slot (int): The needle slot to find an instruction on.

        Returns:
            Pass_Instruction_Type | tuple[Pass_Instruction_Type, Pass_Instruction_Type]:
                The instruction that operates on the given slot.
                If both the front and back needle of the slot are used, returns a tuple of the front needle's instruction then the back needle's instruction.

        Raises:
            IndexError: If the slot is not in the carriage pass.
        """
        if not self.instruction_on_slot(slot):
            raise IndexError(f"No instruction on needle slot {slot} in {self}")
        front_needle = Needle_Position(True, slot, is_slider=False)
        front_instruction = self.instruction_by_needle(front_needle) if front_needle in self._needles_to_instruction else None
        back_needle = Needle_Position(False, slot, is_slider=False)
        back_instruction = self.instruction_by_needle(back_needle) if back_needle in self._needles_to_instruction else None
        if front_instruction is not None and back_instruction is not None:
            return front_instruction, back_instruction
        elif front_instruction is not None:
            return front_instruction
        elif back_instruction is not None:
            return back_instruction
        else:
            raise IndexError(f"No instruction on needle slot {slot} in {self}")

    def instructions_by_needles(self, needles: Sequence[Needle_Specification]) -> list[Pass_Instruction_Type]:
        """
        Args:
            needles (Sequence[Needle_Specification]): Needles involved in the carriage pass.

        Returns:
            list[Pass_Instruction_Type]: The ordered list of instructions that start from the given needles.
        """
        return [self.instruction_by_needle(n) for n in needles]

    def rack_instruction(self, comment: str = "Racking for next carriage pass.") -> Rack_Instruction:
        """
        Args:
            comment (str, optional): Comment to include with the racking instruction. Defaults to "Racking for next carriage pass."

        Returns:
            Rack_Instruction: Racking instruction to set up this carriage pass.
        """
        return Rack_Instruction.rack_instruction_from_int_specification(self.rack, self.all_needle_rack, comment)

    def contains_instruction_type(self, instruction_type: type[Needle_Instruction]) -> bool:
        """Check if the carriage pass contains a specific instruction type.

        Args:
            instruction_type (type(Needle_Instruction)): Instruction type to consider.

        Returns:
            bool: True if the instruction type is used at least once in this carriage pass. False, otherwise.
        """
        return instruction_type in self._instruction_types_to_needles

    def can_add_instruction_type(self, instruction: Needle_Instruction) -> TypeGuard[Pass_Instruction_Type]:
        """Check if an instruction type can be added to this carriage pass.

        Args:
            instruction (Needle_Instruction): The instruction to consider adding to the carriage pass.

        Returns:
            bool: True if the instruction type can be added to this carriage pass. Otherwise, False.

        Notes:
            Compatibility is defined by the first instruction (e.g., Knit and Tuck instructions can share a pass), not by its exact type.
        """
        return self.first_instruction.compatible_in_carriage_pass(instruction)

    def can_add_instruction(self, instruction: Needle_Instruction, rack: int, all_needle_rack: bool) -> TypeGuard[Pass_Instruction_Type]:
        """Check if an instruction can be added to this carriage pass.

        Args:
            instruction (Needle_Instruction): The instruction to consider adding to the carriage pass.
            rack (int): The required racking of this instruction.
            all_needle_rack (bool): The all_needle racking requirement for this instruction.

        Returns:
            bool: True if the instruction can be added to this carriage pass. Otherwise, False.

        Notes:
            Requirements to add to Pass:
            * Instruction must be at the same racking as this carriage pass
            * The instruction's needle cannot already be used in this pass.
            * The instruction must be of a compatible type with the instructions in this pass.
            * If the instruction is directed and uses a yarn carrier, these values must match.

                * If the pass is all-needle knit and the values may be on the same slot (i.e, front and back bed).
                * The slot of this instruction must come after the slot of the last instruction.
        """
        if not self.can_add_instruction_type(instruction):  # Type guards instruction to Pass_Instruction_Type
            return False
        if (
            rack != self.rack
            or all_needle_rack != self.all_needle_rack  # Racks are not compatible
            or instruction.needle in self._needles_to_instruction  # instruction's needle is already used
            or (isinstance(instruction, Two_Needle_Instruction) and instruction.needle_2 in self._needles_to_instruction)  # Second needle is already used
        ):
            return False
        if Carriage_Pass.is_yarn_pass(self) and (not isinstance(instruction, Yarn_to_Needle_Instruction) or self.carrier_set != instruction.carrier_set):
            return False
        if Carriage_Pass.is_directed_pass(self):
            direction = instruction.direction if isinstance(instruction, Directed_Instruction) else Carriage_Pass_Direction.Rightward  # Drops move in the rightward pass
            if self.direction != direction:
                return False
            if self.last_instruction.is_all_needle_pair(instruction, self.rack):
                return self.all_needle_rack
            elif direction is Carriage_Pass_Direction.Leftward:
                return self.last_needle.slot_by_racking(self.rack) > instruction.needle.slot_by_racking(self.rack)
            else:  # Rightward direction
                return self.last_needle.slot_by_racking(self.rack) < instruction.needle.slot_by_racking(self.rack)
        else:
            return True

    def add_instruction(self, instruction: Pass_Instruction_Type, rack: int, all_needle_rack: bool) -> bool:
        """Attempt to add an instruction to the carriage pass.

        Args:
            instruction (Pass_Instruction_Type): The instruction to attempt to add to the carriage pass.
            rack (int): The required racking of this instruction.
            all_needle_rack (bool): The all_needle racking requirement for this instruction.

        Returns:
            bool: True if instruction was added to pass. Otherwise, False implies that the instruction cannot be added to this carriage pass.
        """
        if self.can_add_instruction(instruction, rack, all_needle_rack):
            self._instructions.append(instruction)
            self._needles_to_instruction[instruction.needle] = instruction
            if type(instruction) not in self._instruction_types_to_needles:
                self._instruction_types_to_needles[type(instruction)] = {}
            self._instruction_types_to_needles[type(instruction)][instruction.needle] = instruction
            return True
        else:
            return False

    def can_merge_pass(self, next_carriage_pass: "Carriage_Pass") -> TypeGuard["Carriage_Pass[Pass_Instruction_Type]"]:
        """
        Args:
            next_carriage_pass (Carriage_Pass): A carriage pass that happens immediately after this carriage pass.

        Returns:
            TypeGuard[Carriage_Pass[Pass_Instruction_Type]]: True if these can be merged into one carriage pass. False, otherwise. Guards the next pass to the same instruction type bound as this pass.
        """
        return self.can_add_instruction(next_carriage_pass.first_instruction, next_carriage_pass.rack, next_carriage_pass.all_needle_rack)

    def merge_carriage_pass(self, next_carriage_pass: "Carriage_Pass") -> "TypeGuard[Carriage_Pass[Pass_Instruction_Type]]":
        """Merge the next carriage pass into this carriage pass.

        Args:
            next_carriage_pass (Carriage_Pass): A carriage pass that happens immediately after this carriage pass.

        Returns:
            bool, TypeGuard[Carriage_Pass[Pass_Instruction_Type]]:
                True if the merge was successful. False, otherwise.
                TypeGuard guarantees that the merged pass has the same Pass_Instruction_Type as this pass.
        """
        if not self.can_merge_pass(next_carriage_pass):
            return False
        for instruction in next_carriage_pass:
            added = self.add_instruction(instruction, next_carriage_pass.rack, next_carriage_pass.all_needle_rack)
            assert added, f"Attempted to merge {self} and {next_carriage_pass} but failed to add {instruction}."
        return True

    def add_kicks(self: "Carriage_Pass[Knit_Pass_Instruction]", kicks: Iterable[Kick_Instruction]) -> None:
        """
        Adds the given kick instructions to the carriage pass. These kicks can be added at any slot that is not currently occupied by an instruction.

        Args:
            kicks (Iterable[Kick_Instruction]): The kicks to add to the carriage pass.

        Raises:
            TypeError: If adding kicks to a xfer pass without a specified direction or a kick uses a different carrier set than the one used by this carriage pass.
            IndexError: If adding a kick at a slot that is already occupied by an instruction.
        """
        kicks = list(kicks)  # Single-use iterables are traversed multiple times below.
        if not Carriage_Pass.is_kickable_pass(self):
            raise TypeError(f"Cannot add carrier-kickbacks to pass with instructions of type {type(self.first_instruction)}")
        if any(self.instruction_on_slot(k.position) for k in kicks):
            bad_slot = next(k.position for k in kicks if self.instruction_on_slot(k.position))
            raise IndexError(f"Cannot add kicks to needle slot {bad_slot} because an instruction {self[bad_slot]} is on that slot")
        if any(self.carrier_set != k.carrier_set for k in kicks):
            bad_cs = next(k for k in kicks if k.carrier_set != self.carrier_set)
            raise ValueError(f"Cannot add kicks with a different carrier set. Carrier set of {bad_cs} is not {self.carrier_set}")
        needles_to_kicks: dict[Needle_Specification, Knit_Pass_Instruction] = {k.needle: k for k in kicks}
        self._instruction_types_to_needles.setdefault(Kick_Instruction, {}).update(needles_to_kicks)
        all_instructions = [*self, *kicks]
        needles_to_instruction = {i.needle: i for i in all_instructions}
        sorted_needles = self.direction.sort_needles(needles_to_instruction, self.rack)
        sorted_instructions = [needles_to_instruction[n] for n in sorted_needles]
        self._instructions = sorted_instructions
        self._needles_to_instruction = {i.needle: i for i in self._instructions}

    def add_pause(self, pause_instruction: Pause_Instruction) -> bool:
        """
        Adds the pause instruction to the pass.
        Args:
            pause_instruction (Pause_Instruction): The pause instruction to add.

        Returns
            bool: True if the pause was added, False if it was redundant.
        """
        if self.has_pause:
            return False
        else:
            self._pause_instruction = pause_instruction
            return True

    def execute(self, knitting_machine: Knitout_Knitting_Machine) -> list[Pass_Instruction_Type | Rack_Instruction | Knitout_Comment_Line]:
        """Execute carriage pass with an implied racking operation on the given knitting machine.

        Will default to ordering xfers in a rightward ascending direction.

        Args:
            knitting_machine (Knitting_Machine): The knitting machine to execute the carriage pass on.

        Returns:
            list[Pass_Instruction_Type | Rack_Instruction | Knitout_Comment_Line]:
                A list of executed instructions from the carriage pass.
                Instructions that do not update the machine state are commented.
        """
        executed_instructions: list[Pass_Instruction_Type | Rack_Instruction | Knitout_Comment_Line] = []
        rack_instruction = self.rack_instruction()
        updated = rack_instruction.execute(knitting_machine)
        if updated:
            executed_instructions.append(rack_instruction)
        for instruction in self:
            updated = instruction.execute(knitting_machine)
            if updated:
                executed_instructions.append(instruction)
            else:
                executed_instructions.append(Knitout_No_Op(instruction))
        return executed_instructions

    def __str__(self) -> str:
        """Return string representation of the carriage pass.

        Returns:
            str: String representation showing direction, instruction types, and details.
        """
        string = ""
        indent = ""
        if Carriage_Pass.is_yarn_pass(self):
            string = f"with {self.carrier_set} in {self.direction} direction:"
            if len(self._instruction_types_to_needles) > 1:
                indent = "\t"
                string += "\n"

        for instruction_type, needles in self._instruction_types_to_needles.items():
            string += f"{indent}{instruction_type.instruction_type.value} {list(needles.keys())}"
        if self.rack != 0:
            string += f" at {self.rack}"
        string += "\n"
        return string

    def __list__(self) -> list[Needle_Instruction]:
        """Convert carriage pass to list of knitout lines.

        Returns:
            list[Needle_Instruction]: The list of needle instructions that form this carriage pass.
        """
        return [*self]

    def __len__(self) -> int:
        """Get the number of instructions in the carriage pass.

        Returns:
            int: Number of instructions in the carriage pass.
        """
        return len(self._instructions)

    def __repr__(self) -> str:
        """Return detailed representation of the carriage pass.

        Returns:
            str: String representation of the internal instructions list.
        """
        return str(self._instructions)

    def __iter__(self) -> Iterator[Pass_Instruction_Type]:
        """Iterate over the instructions in the carriage pass.

        Returns:
            Iterator[Pass_Instruction_Type]: Iterator over the instructions.
        """
        return iter(self._instructions)

    @overload
    def __getitem__(self, index: int) -> Pass_Instruction_Type: ...

    @overload
    def __getitem__(self, index: slice) -> list[Pass_Instruction_Type]: ...

    def __getitem__(self, item: int | slice) -> Pass_Instruction_Type | list[Pass_Instruction_Type]:
        """Get instruction(s) by index or slice.

        Args:
            item (int | slice): Index or slice to retrieve.

        Returns:
            Pass_Instruction_Type | list[Pass_Instruction_Type]: Instruction or list of instructions at the specified index/slice.
        """
        return self._instructions[item]

    def __hash__(self) -> int:
        """
        Returns:
            int: Hash value based on creation time.
        """
        return hash(self._creation_time)

    _cp_made: ClassVar[int] = 0

    @staticmethod
    def _next_cp() -> int:
        """
        Tick up the count of knitout_lines instantiated.
        Returns:
            int: The current line count before the number ticked up.
        """
        cur = Carriage_Pass._cp_made
        Carriage_Pass._cp_made += 1
        return cur


@overload
def carriage_pass_typed_to_first_instruction(
    first_instruction: Xfer_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Xfer_Instruction]: ...


@overload
def carriage_pass_typed_to_first_instruction(
    first_instruction: Split_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Split_Instruction]: ...


@overload
def carriage_pass_typed_to_first_instruction(
    first_instruction: Drop_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Drop_Instruction]: ...


@overload
def carriage_pass_typed_to_first_instruction(
    first_instruction: Knit_Pass_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Knit_Pass_Instruction]: ...


@overload
def carriage_pass_typed_to_first_instruction(
    first_instruction: Miss_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Miss_Instruction]: ...


def carriage_pass_typed_to_first_instruction(
    first_instruction: Xfer_Instruction | Split_Instruction | Drop_Instruction | Knit_Pass_Instruction | Miss_Instruction,
    rack: int,
    all_needle_rack: bool,
) -> Carriage_Pass[Xfer_Instruction] | Carriage_Pass[Split_Instruction] | Carriage_Pass[Drop_Instruction] | Carriage_Pass[Knit_Pass_Instruction] | Carriage_Pass[Miss_Instruction]:
    """
    Args:
        first_instruction (Needle_Instruction): First instruction to carriage pass.
        rack (int): The racking of the carriage pass.
        all_needle_rack (bool): True if the carriage pass operates at an all needle rack.

    Returns:
        Carriage_Pass[Pass_Instruction_Type]: The carriage pass typed to the type of the first instruction.
    """
    if isinstance(first_instruction, Xfer_Instruction):
        return Carriage_Pass[Xfer_Instruction](first_instruction, rack, all_needle_rack)
    elif isinstance(first_instruction, Split_Instruction):
        return Carriage_Pass[Split_Instruction](first_instruction, rack, all_needle_rack)
    elif isinstance(first_instruction, Drop_Instruction):
        return Carriage_Pass[Drop_Instruction](first_instruction, rack, all_needle_rack)
    elif isinstance(first_instruction, Knit_Pass_Instruction):
        return Carriage_Pass[Knit_Pass_Instruction](first_instruction, rack, all_needle_rack)
    elif isinstance(first_instruction, Miss_Instruction):
        return Carriage_Pass[Miss_Instruction](first_instruction, rack, all_needle_rack)
    else:
        raise TypeError(f"Instruction {first_instruction} is not recognized as a type of carriage pass.")


@overload
def carriage_pass_of_instructions(instructions: Sequence[Knit_Pass_Instruction], rack: int = 0, all_needle_rack: bool = False) -> Carriage_Pass[Knit_Pass_Instruction]: ...


@overload
def carriage_pass_of_instructions[Pass_Instruction_Type: Knit_Pass_Instruction | Drop_Instruction | Miss_Instruction | Split_Instruction | Xfer_Instruction](
    instructions: Sequence[Pass_Instruction_Type], rack: int = 0, all_needle_rack: bool = False
) -> Carriage_Pass[Pass_Instruction_Type]: ...


def carriage_pass_of_instructions(instructions: Sequence[Any], rack: int = 0, all_needle_rack: bool = False) -> Carriage_Pass[Any]:
    """
    Args:
        instructions (Sequence[Pass_Instruction_Type]): Instructions in the order that forms the carriage pass.
        rack (int, optional): Rack value of the carriage pass. Defaults to 0.
        all_needle_rack (bool, optional): If True, sets carriage pass to all needle racking. False by default.

    Returns:
        Carriage_Pass: The carriage pass formed by these instructions.
            Knit, tuck, and kick instructions are typed as Carriage_Pass[Knit_Pass_Instruction] because they can share a pass.
    """
    cp = carriage_pass_typed_to_first_instruction(instructions[0], rack, all_needle_rack)
    for instruction in instructions[1:]:
        cp.add_instruction(instruction, rack, all_needle_rack)
    return cp
