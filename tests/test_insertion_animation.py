"""Verify that insertional translocation captions follow the selected cuts."""

import dataclasses

from illustrations.genetics.chromosome_review import c01_insertional_translocation as recipe


#============================================
def test_custom_cut_sites_update_the_captions() -> None:
	settings = dataclasses.replace(recipe.C01, donor_cuts=(200, 251), recipient_cut=271,
		body_width=48, separate_steps=2, transfer_steps=2, insert_steps=2)
	frames = tuple(recipe.frames(settings))
	assert 'Follow the gene D' in frames[0][0]
	assert 'Insert D between M and N' in frames[settings.insertion_complete_frame][0]
	assert 'The donor loses D. The recipient gains it.' in frames[-1][0]
