#!/bin/bash

output="data/3July_amp7.5.2"
mkdir -p "$output"

for sweep in data/4July_b8 data/4July_b9
do
    tag=$(basename "$sweep")

    for freq_folder in "$sweep"/*
    do
        [ -d "$freq_folder" ] || continue

        name=$(basename "$freq_folder")
        mkdir -p "$output/$name"

        for wav in "$freq_folder"/*.wav
        do
            [ -e "$wav" ] || continue

            base=$(basename "$wav")

            # Skip hidden files like ._filename.wav
            [[ "$base" == .* ]] && continue

            cp "$wav" "$output/$name/${tag}.wav"
        done
    done
done
