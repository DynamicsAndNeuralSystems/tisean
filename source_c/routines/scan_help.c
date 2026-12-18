/*
 *   This file is part of TISEAN
 *
 *   Copyright (c) 1998-2015 Rainer Hegger, Holger Kantz, Thomas Schreiber
 *
 *   TISEAN is free software; you can redistribute it and/or modify
 *   it under the terms of the GNU General Public License as published by
 *   the Free Software Foundation; either version 2 of the License, or
 *   (at your option) any later version.
 *
 *   TISEAN is distributed in the hope that it will be useful,
 *   but WITHOUT ANY WARRANTY; without even the implied warranty of
 *   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *   GNU General Public License for more details.
 *
 *   You should have received a copy of the GNU General Public License
 *   along with TISEAN; if not, write to the Free Software
 *   Foundation, Inc., 51 Franklin St, Fifth Floor, Boston, MA  02110-1301  USA
 */
/*Author: Rainer Hegger Last modified: March 29th, 1998 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* keep in step with VERSION in source_f/help.f */
#define TISEAN_VERSION "TISEAN 3.0.1"

/* -h or --help: show the options (the caller does that and exits).
   --version: print the version and exit, without reading any input. */
int scan_help(int n,char **in)
{
  int i;
  
  for (i=1;i<n;i++)
    if (strcmp(in[i],"--version") == 0) {
      printf("%s\n",TISEAN_VERSION);
      exit(0);
    }
  for (i=1;i<n;i++)
    if (((in[i][0] == '-') && (in[i][1] == 'h')) || (strcmp(in[i],"--help") == 0))
      return 1;
  return 0;
}
