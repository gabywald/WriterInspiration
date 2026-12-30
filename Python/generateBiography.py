#!/usr/bin/python3
# -*- coding: utf-8 -*-

__author__ = "Gabriel Chandesris"
__copyright__ = "CC Gabriel Chandesris (2020)"
__credits__ = ""
__licence__ = "GNU GENERAL PUBLIC LICENSE v3"
__version__ = "1.0.0"
__maintainer__ = "Gabriel Chandesris"
__email__ = "gabywald[at]laposte.net"
__contact__ = "gabywald[at]laposte.net"
__status__ = "Development"

## ## ## ## ## Generate some Ideas from associated resources !

import random
import re

from BiographicTable import BiographicTable
from BiographicTable import selectRandomBiographic
from BiographicTable import selectRandomEquipment
from BiographicTable import selectBiographicElements


def _parseWildcardConstraint( val ) :
    """Parse '*' or '*[except <exclusion>]' into (is_wildcard, exclusion)."""
    if (val == "*") :
        return (True, None)
    match = re.match(r"^\*\[except\s+(.+?)\]$", val)
    if (match != None) :
        return (True, match.group(1).strip())
    return (False, None)


def _selectCablageFromTables( equipments ) :
    """Select a random cablage item from the cablage sub-tables if available."""
    if (not equipments or "Equipement" not in equipments) :
        return None
    root = equipments[ "Equipement" ]
    cablageLinks = [
        (root.contents[i].strip(), root.linksTo[i])
        for i in range(0, len(root.linksTo))
        if root.linksTo[i] != None and root.linksTo[i].startswith("Cablage-") and root.linksTo[i] in equipments
    ]
    if (not cablageLinks) :
        return None
    label, link = random.choice(cablageLinks)
    detail = selectRandomEquipment(equipments, link)
    return "%s : %s" % (label, detail) if detail else label


def formatEquipmentOrSoftwareAddin( item, equipments ) :
    """Format equipment, cablage, cailloux, and software ('logiciel') addins; return None otherwise."""
    if ("=" not in item) :
        return None
    key, val = item.split("=", 1)
    val = val.strip()

    if (key == "EquipementCybernetique") :
        isWildcard, _ = _parseWildcardConstraint(val)
        if (isWildcard) :
            selected = selectRandomEquipment(equipments)
            return "Équipement cybernétique : %s" % (selected if selected else "au choix")
        return "Équipement cybernétique : %s" % (val)

    if (key == "Cailloux") :
        countMatch = re.match(r"^(.*?)\[(\d+)\]$", val)
        if (countMatch != None) :
            return "Cailloux : %s (x%s)" % (countMatch.group(1).strip(), countMatch.group(2))
        return "Cailloux : %s" % (val)

    if (key == "cablage") :
        isWildcard, exclusion = _parseWildcardConstraint(val)
        if (isWildcard) :
            selected = _selectCablageFromTables(equipments)
            constraint = "au choix, sauf %s" % (exclusion) if exclusion else "au choix"
            if (selected) :
                return "Câblage (%s) : %s" % (constraint, selected)
            return "Câblage : %s" % (constraint)
        return "Câblage : %s" % (val)

    if (key == "logiciel" or key.startswith("logiciel:")) :
        category = key.split(":", 1)[1].strip() if ":" in key else None
        prefix = "Logiciel (%s)" % (category) if category else "Logiciel"
        isWildcard, exclusion = _parseWildcardConstraint(val)
        if (isWildcard) :
            choiceText = "au choix (sauf %s)" % (exclusion) if exclusion else "au choix"
            return "%s : %s" % (prefix, choiceText)
        return "%s : %s" % (prefix, val)

    return None


def main( numberOfResults = 10 ) :
    """Generate and print random character biography elements."""
    biotables = BiographicTable.loadBiographicsTables()
    jobs = BiographicTable.loadJobsToSkills()
    skills = BiographicTable.loadSkills()
    equipments = BiographicTable.loadEquipmentTables()

    ## print( biotables )
    ## print( selectRandomBiographic( biotables ) )
    ## print( jobs )
    ## for elt in jobs : 
    ##     print( jobs[ elt ] )
    ## print( talents )
    ## for elt in talents : 
    ##     print( talents[ elt ] )

    res = selectBiographicElements( numberOfResults )

    for elt in res : 
        print( "%s " %( elt.contents[1] ) )
        for item in elt.addins : 
            if (item.startswith( "talent:" ) ) : 
                if (item == "talent:*"):
                     skill = random.choice(list(skills.values()))
                else : 
                    job = item[item.index(":")+1:item.index("=")]
                    val = item[item.index("=")+1:]
                    skill = None
                    if (val == "all") : 
                        print( "\t%s%s" %( job , jobs[ job ].skills )  )
                        for elt in jobs[ job ].skills : 
                            skill = skills[ elt ]
                            print( "\t%s\t%s\t%s" %( skill.name, skill.level, skill.possibilities ) )
                    elif (val != "*") : 
                        skill = skills[ job ]
                    else : 
                        jobSkill = jobs[ job ]
                        skill = skills[ random.choice( jobSkill.skills ) ]
                    level = skill.level
                    if (val != '*'):
                        level = val
                        ## NOTE value here !!
                    print( "\t%s\t%s\t%s" %( skill.name, skill.level, skill.possibilities ) )
            else :
                formatted = formatEquipmentOrSoftwareAddin( item, equipments )
                if (formatted != None) :
                    print( "\t%s" %( formatted ) )
                else :
                    print( "\t%s" %( item ) )


if __name__ == "__main__" :
    main()

## TODO avoid double results
## TODO better treatment of jobs ('metiers')
## TODO better treatment of GodFather's ('Parrain')
## TODO better treatment of debts (debtTo & debtFrom)
## TODO better treatment of some elements ('credit', ...)

