# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains **Points of Light** - a tabletop RPG campaign setting expansion originally published for D&D 4th Edition. The project consists of Russian translations and adaptations of the original Points of Light modules, covering four distinct campaign regions.

The content is structured as a series of detailed game setting documents containing:
- Regional descriptions and lore
- Hexagonal grid maps with location references
- Detailed location descriptions
- Monster encounter tables
- Rumors and adventure hooks
- NPCs and settlement details

## Repository Structure

```
ttrpg-tex/
├── input_md/
│   ├── PointsOfLight-00.md      # Introduction and overview
│   ├── PointsOfLight-01.md      # Wildlands region
│   ├── PointsOfLight-02.1.md    # Southlands region (part 1)
│   ├── PointsOfLight-02.2.md    # Southlands region (part 2)
│   ├── PointsOfLight-03.1.md    # Borderlands region (part 1)
│   ├── PointsOfLight-03.2.md    # Borderlands region (part 2)
│   └── PointsOfLight-04.md      # Acheront Swamp region
└── CLAUDE.md
```

## Content Format

All content is in **Markdown format** with:
- Russian language text
- Hexadecimal grid notation (e.g., 0211, 1213) for location references
- Structured sections including introduction, overviews, map keys, and detailed descriptions
- Tables for rumors, monsters, and geographic features
- Game-system-agnostic stat blocks (requiring adaptation to specific D&D editions)

## Key Concepts

### Hex Grid System
- Locations are referenced using 4-digit hex codes (e.g., 0211)
- First two digits: column number (01-20+)
- Last two digits: row number within that column
- Each region contains a hex map showing geographic features, settlements, and points of interest

### Region Types
1. **Wildlands** - Post-fall civilization with isolated settlements, monster-infested wilderness
2. **Southlands** - Frontier territory where players can establish holdings and expand civilization
3. **Borderlands** - War-torn region between rival factions (focuses on human conflict)
4. **Acheront Swamp** - Planar anomaly with extraplanar creatures and dark mysteries

### Location Descriptions
Each hex may contain:
- Settlements (cities, towns, villages, hamlets)
- Geographic features (forests, deserts, mountains, swamps)
- Ruins and dungeons
- Monster lairs
- Points of interest

## Common Tasks

### Editing Content
- Ensure consistency in hex references across documents
- Maintain Russian language terminology for locations and NPCs
- Preserve the game-system-agnostic format (reference material only, no system-specific mechanics)
- Keep location descriptions aligned with the "Points of Light" philosophy: scattered civilization with dangerous wilderness

### Adding New Content
- New locations should be numbered according to hex grid system
- Include appropriate encounter tables and rumor hooks
- Maintain consistency with region characteristics and tone
- Cross-reference related locations across documents

### Translation/Localization Notes
- Content is Russian translation of English original
- Game terms (D&D specific) may have standardized Russian translations
- Location names should maintain thematic consistency with their regions

## Game System Notes

The content is system-agnostic and requires adaptation:
- Stat blocks use generic format (Class, Level/Hit Dice)
- Readers must reference their specific D&D ruleset for mechanics
- Equipment, spells, and abilities are described generically
- Special note: "Myrmidon" is a lawful evil paladin variant in original material

## Related Resources

- **Original Material**: Published by Wizards of the Coast as Points of Light (D&D 4e supplement)
- **Editor**: Tim Shorts
- **Developers**: Erin "Blackdirge" Rudel
- **Cartography**: Robert Conley
- **Translators/Contributors**: Various (see individual document credits)
