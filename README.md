In the terminal, should install matplotlib and numpy.
Tkinter should be automatically installed. 

Currently, all planets except for Jupiter and Saturn have a fixed y-scale. The smallest planets may not have a very visible dip. To change this, change the 0.998 value in
the else statement. 
            if planet_name in ["Jupiter", "Saturn"]:
                # Allow rescaling for very deep transits
                lower = max(0, 1 - depth * 1.3)
            else:
                # Fixed scale for smaller planets so differences are visible
                lower = 0.998
You can change which planets have an automatic y-axis rescaling by inserting different planets inside the if statement. 
Due to this rescaling of the y-values, the jupiter and saturn dips don't seem to change in depth. They do! Important to point out the different y-values. 


