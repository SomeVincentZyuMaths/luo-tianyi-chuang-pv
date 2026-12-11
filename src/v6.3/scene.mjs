import {buildWindow} from '../v6.2/scene.mjs';
import {writeSets} from '../v6.2/sets.mjs';
import {observatory} from './observatory.mjs';
import {platform} from './platform.mjs';
import {beacon} from './beacon.mjs';
buildWindow(128,84);
writeSets('locations',{observatory:observatory(),...platform(),...beacon()});
