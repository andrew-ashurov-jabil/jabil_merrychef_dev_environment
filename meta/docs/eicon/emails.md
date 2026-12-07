Hi Borys,
 
Sorry for the delay in coming back to you; I was out of office last week. Thanks for working through the specs, and for confirming conversion is within the Milestone 2 scope. Answers below in the same order.
 
Field mapping
 
A comparison and mapping proposal works well. Could you show each field as one of three types: maps directly, needs a default, or dropped? I'll agree the defaults with Gary and the culinary team. The dropped list is what the user warning will be built from.
 
Gary has sent four example .cbr cookbooks and Chandu's converter code. If the code still hasn't come through after Gary resent it, let me know, as your filter may be blocking the .zip. Chandu is happy to take questions directly. The converter was built by reverse engineering the format, so treat it as a guide rather than a reference implementation. Gary is also tracking down the .cbr handling code in the eikon QTS firmware and will forward it when he has it. If you need a more complex example cookbook, I can send one.
 
Validation flag
 
Reusing the preheat approach is good. Two additions: the flag should clear only when the user has opened and saved the recipe, and exporting a conneX cookbook that still contains flagged recipes should warn the user (warn, not block).
 
Images
 
Agree, no upscaling. Please flag any image below the conneX spec, keep the eikon image as a placeholder so the recipe isn't left blank, and let the user replace it from the picture library. [We haven't tested images through the converter yet; today they are replaced manually.] I'll include the image spec with the files on the 30th.
 
Settings
 
Yes, a short conversion flow, run at import before anything is written to the library:
 
User imports the .cbr and selects "convert to conneX".
Summary screen shows recipes found, fields dropped, images below spec, and any oven settings in the file.
Settings are listed individually with include or exclude, defaulting to exclude.
User confirms, and the converted recipes land in the library with the review flag.
The original eikon file stays untouched.
 
The same include or exclude control on export would also stop settings such as the scheduler spreading between ovens, which Gary raised at the gate review.
 
Direction
 
I'm happy with the abstract cookbook approach if it doesn't add time or cost. conneX to eikon isn't a requirement, so if the field mapping shows it needs extra work, please drop it rather than build it.
 
On your clarification: yes, importing, editing and exporting eikon files without converting them is a valid use case. Some of our largest customers will keep running eikon estates.
 
Thank you,
Michael
 
Michael Parker MSc CMgr FCMI
Product Manager (Digital Systems & Connectivity)



Hi Borys,
 
One feature I want to confirm against scope: converting an eikon cookbook into a conneX cookbook. Customers upgrading from eikon to conneX need to bring their menus with them, and it’s been flagged internally as a priority.
 
Milestone 2 covers importing and exporting both formats. I can’t see conversion between them stated explicitly. Can you confirm whether it’s included?
 
My understanding is that because the app will already read .cbr and write conneX JSON, conversion should mostly be a mapping layer between the two data models. I’d like your view on that, and on how you’d handle the following:
 
Field mapping: fields that exist in one format but not the other. Where conneX needs a value eikon doesn’t hold, we’d want a sensible default; where eikon data can’t carry across, the user should get a clear warning listing what was dropped.
Validation flag: converted recipes should be marked as needing checking before use. Cook parameters set for an eikon cavity won’t always give the same result on a conneX, so we don’t want them to look ready to cook.
Images: eikon images are lower resolution than the conneX screen needs. This links to the image-quality point I’ll send separately.
Settings: oven settings in the eikon file should be an explicit include or exclude choice, not carried across by default.
Direction: eikon to conneX only. We don’t need conneX to eikon.
 
Gary owes you the eikon file spec. I’ll also ask him whether the code from our earlier .cbr conversion work is still available, as it may save time on the mapping.
 
Thank you,
Michael
 
Michael Parker MSc CMgr FCMI
Product Manager (Digital Systems & Connectivity)



Sure – I’ve added unencrypted zip file to https://dev.azure.com/WelBilt/Merrychef%20eikon/_workitems/edit/140123
 

Hi Borys,
 
I’ve installed 7zip but the encryption mechanism wasn’t working – I could open the files without providing the password.
It’s probably user error – let me keep trying.
 
Password will be “MenuConnect2026”.
 
Thanks
Gary


Hi Borys,
 
I’ve tried disguising the scripts in a double zipped file with the file suffix changed – sent about an hour ago.
 
Let me know if you haven’t received.
 
Thanks
Gary