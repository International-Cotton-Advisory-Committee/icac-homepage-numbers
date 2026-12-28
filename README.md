# ICAC homepage numbers
Every day a small program reads the world cotton totals from the [ICAC Open Data Dashboard](https://icac.shinyapps.io/ICAC_Open_Data_Dashboaard/) and saves them in `numbers.json`. The icac.org homepage shows those figures.
If the dashboard can't be read, or a figure changes by more than 10%, the last good numbers stay.
To run it by hand: Actions > Update homepage numbers > Run workflow.
