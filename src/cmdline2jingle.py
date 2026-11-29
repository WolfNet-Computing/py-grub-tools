#!/usr/bin/env python3
## @file cmdline2jingle.py
# @brief Makes a small tune file that GRUB2 can play.
#
# @details
# This program turns numbers for a tune into the special file format used by
# the GRUB2 `play` command.
#
# The first number is the tempo.  The other numbers come in pairs.  In each
# pair, the first number says how high or low the note is, and the second number
# says how long it lasts.  A pitch of zero means silence instead of a note.
#
# The program stores the tempo in 4 bytes and stores every pitch or duration in
# 2 bytes.  GRUB2 expects the bytes to be in this exact size and order.  The
# finished file is saved with the name supplied as the `file` argument.
#
# @project Tune Maker for GRUB2
# @author John Wolfe
# @date 29/Nov/2026
# @copyright Copyright 2026 WolfNet Computing C.I.C.
#
# @section cmdline2jingle_usage Usage
# Run the script with a destination file and quoted tune data:
# @code
# python src/cmdline2jingle.py tune.bin -t "120 440 4 660 4"
# @endcode
#
# @section cmdline2jingle_encoding Binary encoding
# The first tune number is written as 4 bytes.  Each pitch or duration number
# is written as 2 bytes.  GRUB2 reads these values in the order that they are
# written.  A speed of 60 means each base note lasts 1 second, and a speed of
# 120 means each base note lasts half a second.

# Copyright 2026 WolfNet Computing C.I.C.

#    Licensed under the Apache License, Version 2.0 (the "License");
#    you may not use this file except in compliance with the License.
#    You may obtain a copy of the License at

#        http://www.apache.org/licenses/LICENSE-2.0

#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS,
#    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#    See the License for the specific language governing permissions and
#    limitations under the License.

# @brief Parts of Python that are used for reading options, doing arithmetic,
#        and creating the bytes written to the tune file.
import argparse
import math
import struct

# @brief Third-party dependencies; none are currently required.

# @brief Local application dependencies; none are currently required.

#-------------------------------------------------------------------------------

## @brief Program entry point.
# @details
# These instructions run when this file is started directly, but not when the
# file is used as a library by another Python program.  The program reads the
# command-line choices, turns tune numbers into bytes, and writes those bytes
# to the chosen file.
#
# @note Reading a separate text file with `--input` is not implemented yet.
#       With `--verbose`, the program explains that this choice is not ready.
#
# @see argparse.ArgumentParser
if __name__ == "__main__":
    ## @brief Creates the command-line question-and-answer tool.
    # @details This object understands the allowed options and how to read their
    #          values from the command entered by the user.
    parser = argparse.ArgumentParser()

    ## @brief Adds the option that asks the program to show extra information.
    # @details If `-v` or `--verbose` is present, status messages are printed.
    #          Without this option, the program normally does not print messages.
    parser.add_argument("-v", "--verbose", help="Verbose output, show the command output on the screen. Otherwise, the command should exit silently.", action="store_true")

    ## @brief Adds the required name of the file to create.
    # @details The user gives this name without an option name.  The program
    #          opens the file and replaces its contents with the tune bytes.
    parser.add_argument("file", help="The file to output the formatted tune to.")

    ## @brief Starts a group where the user chooses only one input method.
    # @details This allows tune numbers from the command line or a text file,
    #          but not both at the same time.
    group = parser.add_mutually_exclusive_group()

    ## @brief Adds the option for writing tune numbers directly on the command line.
    # @details The numbers start with tempo, then alternate between pitch and
    #          duration.  Spaces separate the numbers and quotation marks keep
    #          the whole tune together as one command-line value.
    group.add_argument("-t", "--tune", help="The list of integers that make the tune, separated by spaces and surrounded by quotes. The first number is tempo, then pairs of numbers for pitch and duration respectively. The tempo is the base for all note durations. 60 gives a 1-second base, 120 gives a half-second base, etc. Pitches are Hz. Set pitch to 0 to produce a rest.")

    ## @brief Adds the option for a tune stored in a text file.
    # @details This option accepts a file name for a future text-file feature.
    #          The current program does not read or convert that file.
    group.add_argument("-i", "--input", help="The text file to use as input, must contain information that is formatted the same way as the \"-t\" or \"--tune\" argument in GRUB.")

    ## @var args
    # @brief Stores the choices read from the command line.
    # @details The result makes it easy to ask whether verbose mode was chosen,
    #          what output file name was given, and whether a tune or input file
    #          was provided.
    args = parser.parse_args()

    ## @brief Runs this section when tune numbers were entered directly.
    # @details It converts each number into the format GRUB2 understands, then
    #          writes all the converted values to the output file.
    if args.tune != None:
        ## @brief Prints a short notice when extra information is requested.
        # @details This notice appears only when `--verbose` was selected.
        if args.verbose:
            print("Tune mode selected.")

        ## @var tune
        # @brief Holds the tune numbers while they are processed.
        # @details It begins as a list of number words separated by spaces.
        #          Each word is later replaced with the bytes that GRUB2 needs.
        #          The first word is tempo; the remaining words alternate between
        #          pitch and duration.
        tune = args.tune.rsplit(" ")

        ## @brief Visits every tune number one at a time.
        # @details The first number is treated as tempo.  Every later number is
        #          treated as a pitch or duration, with pitches and durations
        #          alternating in the tune.
        # @param i The position of the number currently being processed.
        for i in range(len(tune)):
            ## @brief Converts the first number, which is the tempo.
            # @details The number is changed from text into an integer.  When
            #          verbose mode is on, the program also explains the base
            #          length of a note.  The tempo is then stored in 4 bytes.
            if i == 0:
                ## @brief Prints tempo details when verbose mode is on.
                # @details It divides the tempo by 60 to show the base note length
                #          in seconds.
                if args.verbose:
                    print(f"The Tempo is set to: {tune[0]}.")
                    print(f"This will result in a base note duration of {int(tune[0]) / 60}")
                tune[i] = struct.pack('<I', int(tune[i]))
            else:
                ## @brief Converts a pitch or duration number.
                # @details The number is changed from text into an integer and
                #          stored in 2 bytes.
                tune[i] = struct.pack('<H', int(tune[i]))

                ## @brief Checks whether this number is a pitch or a duration.
                # @details Odd positions are pitches.  Even positions are durations.
                if math.fmod(i, 2) != 0:
                    ## @brief Prints the pitch when verbose mode is on.
                    # @details It includes the position in the tune as a note label.
                    if args.verbose:
                        # This is a number representing note pitch.
                        print(f"The Pitch for note {i} is: {tune[i]}.")
                else:
                    ## @brief Prints the duration when verbose mode is on.
                    # @details This branch handles the even-position duration
                    #          following a pitch in the tune.
                    if args.verbose:
                        # This is a number representing note duration
                        print(f"The Pitch for the note {i} is: {tune[i]}.")

        ## @var f
        # @brief Opens the tune file for writing.
        # @details Opening the file in binary mode prepares it to receive
        #          the raw bytes rather than ordinary text.  Existing contents
        #          are replaced.
        f = open(args.file, "wb")

        ## @brief Copies each converted value into the output file.
        # @details The values are written in the same order as tempo, pitch,
        #          duration, pitch, and duration in the original tune.
        # @param i The position of the value currently being written.
        for i in range(len(tune)):
            f.write(tune[i])

        ## @brief Refers to the file's close method.
        # @details This line names `close` but does not currently add parentheses,
        #          so it does not actually call the method.
        # @note This description records the code exactly; no behavior was changed.
        f.close

    ## @brief Handles the optional text-file choice.
    # @details This runs if `--input` or `-i` was supplied.
    # @warning The program cannot read the text file yet.
    elif args.input != None:
        ## @brief Prints a not-yet-supported notice when extra information is on.
        # @details The notice appears only in verbose mode.
        if args.verbose:
            print("File input mode not implemented.")
